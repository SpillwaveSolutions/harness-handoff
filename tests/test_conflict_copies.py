#!/usr/bin/env python3
"""Open conflicts across compactions and merges (WORKLOG-SPEC section 6).

A compaction writes each open conflict of an item again, beside the item's
snapshot. These tests merge logs the way git's union merge does, all lines of
both sides, and check that no open conflict is lost, none counts twice, and
none that was cleared comes back.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin", "wiki-ticket"))
import ulid  # noqa: E402
from compact import check_resurrection, compact, merge_rescue  # noqa: E402
from fold import fold  # noqa: E402

START, REAL = 1790000000000, ulid.new
TITLE = {"field": "title", "local": "a", "remote": "b"}
PRIORITY = {"field": "priority", "local": "P1", "remote": "P2"}


def at(ms):
    return REAL(START + ms)


def event(ms, op, item="I", actor="r", **sets):
    return {"ev": at(ms), "item": item, "op": op, "actor": actor,
            "ts": "2026-09-21T00:00:00Z", "set": sets}


def oldest(ms, conflict, **more):
    """A copy from 0.25.2 or before: it names no place."""
    return dict(event(ms, "conflict", actor="compactor", **conflict), **more)


def from_0_25_3(rows):
    """The lines as 0.25.3 wrote them."""
    return [{k: v for k, v in row.items() if k not in ("settled", "conflict_id")}
            for row in rows]


class Logs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.todo = os.path.join(self.dir, "todo.jsonl")
        self.done = os.path.join(self.dir, "done.jsonl")
        self.create = event(0, "create", title="I", status="todo")

    def write(self, rows):
        for path, lines in ((self.todo, rows), (self.done, [])):
            with open(path, "w", encoding="utf-8") as fh:
                fh.writelines(json.dumps(row) + "\n" for row in lines)

    def read(self):
        rows = []
        for path in (self.todo, self.done):
            with open(path, encoding="utf-8") as fh:
                rows += [json.loads(line) for line in fh]
        return rows

    def compacted(self, rows, ms):
        """The lines after a compaction at `ms`. Another item changes just
        before, so the compaction always rewrites the log."""
        self.write(rows + [event(ms - 1, "create", item="O%d" % ms,
                                 status="todo")])
        with mock.patch.object(ulid, "new", lambda _ms=None: at(ms)):
            compact(self.todo, self.done)
        return self.read()

    def item(self, *sides):
        self.write([row for side in sides for row in side])
        return fold([self.todo, self.done]).items["I"]

    def conflicts(self, *sides):
        return self.item(*sides).get("_conflicts") or []

    def fields(self, *sides):
        return sorted(c["field"] for c in self.conflicts(*sides))


class TestTheOldestCopies(Logs):
    def test_two_equal_copies_stay_two(self):
        copies = [oldest(5, TITLE), oldest(6, TITLE)]
        rows = [self.create] + copies
        self.assertEqual(self.conflicts(rows), [TITLE] * 2)
        for ms in (100, 200, 300):
            rows = self.compacted(rows, ms)
            with self.subTest(compaction=ms):
                self.assertEqual(self.conflicts(rows), [TITLE] * 2)
                self.assertEqual(self.conflicts(rows, copies), [TITLE] * 2)

    def test_a_cleared_conflict_stays_cleared(self):
        """The old copy comes back after the write that cleared it, and again
        after any number of compactions."""
        for name, copy in (("same line", oldest(5, TITLE)),
                           ("another copy", oldest(60, TITLE)),
                           ("counted copy", oldest(60, TITLE, equal_before=0))):
            before = [copy] if name == "same line" else [event(5, "conflict", **TITLE)]
            rows = self.compacted([self.create] + before, 20)
            self.assertEqual(self.conflicts(rows, [copy]), [TITLE])
            rows = rows + [event(50, "update", title="c")]
            for ms in (100, 200, 300):
                with self.subTest(copy=name, before_compaction=ms):
                    self.assertEqual(self.conflicts(rows, [copy]), [])
                rows = self.compacted(rows + [copy], ms)

    def test_a_copy_with_no_newer_one_beside_it_counts(self):
        rows = from_0_25_3(self.compacted([self.create], 20))
        self.assertEqual(self.conflicts(rows, [oldest(60, TITLE)]), [TITLE])


class TestTwoBranchesThatEachCompact(Logs):
    def branches(self, mine, theirs):
        """Each side adds its events to the same item and compacts."""
        return (self.compacted([self.create] + mine, 100),
                self.compacted([self.create] + theirs, 200))

    def assert_same_after_compaction(self, rows):
        want = self.item(rows)
        for ms in (1000, 1100):
            rows = self.compacted(rows, ms)
            self.assertEqual(self.item(rows), want)
        return rows

    def test_both_conflicts_stay_open(self):
        mine, theirs = self.branches([event(10, "conflict", **TITLE)],
                                     [event(20, "conflict", **PRIORITY)])
        self.assertEqual(self.fields(mine, theirs), ["priority", "title"])
        self.assertEqual(self.item(mine, theirs), self.item(theirs, mine))
        rows = self.assert_same_after_compaction(mine + theirs)
        # A third branch brings the lines of both sides back.
        self.assertEqual(self.item(rows, mine, theirs), self.item(rows))

    def test_the_side_with_the_older_events_can_compact_last(self):
        mine = self.compacted([self.create, event(10, "conflict", **TITLE)], 200)
        theirs = self.compacted([self.create, event(20, "conflict", **PRIORITY)], 100)
        self.assertEqual(self.fields(mine, theirs), ["priority", "title"])

    def test_a_copy_written_before_the_other_side_s_last_event_stays(self):
        """The watermark goes by time, and must not drop the copy."""
        mine = self.compacted([self.create, event(10, "conflict", **TITLE)], 100)
        theirs = self.compacted([self.create, event(500, "conflict", **PRIORITY)], 600)
        self.assertEqual(self.fields(mine, theirs), ["priority", "title"])
        self.assertEqual(fold([self.todo, self.done]).orphans, [])

    def test_two_equal_conflicts_stay_two_and_a_shared_one_stays_one(self):
        mine, theirs = self.branches([event(10, "conflict", **TITLE)],
                                     [event(20, "conflict", **TITLE)])
        self.assertEqual(self.conflicts(mine, theirs), [TITLE] * 2)
        shared = event(5, "conflict", **TITLE)
        mine, theirs = self.branches([shared], [shared, event(20, "link")])
        self.assertEqual(self.conflicts(mine, theirs), [TITLE])

    def test_a_conflict_that_the_later_side_cleared_stays_cleared(self):
        shared = event(5, "conflict", **TITLE)
        mine, theirs = self.branches([shared], [shared, event(20, "update", title="c")])
        item = self.item(mine, theirs)
        self.assertNotIn("_conflicts", item)
        self.assertEqual(item["title"], "c")
        rows = self.assert_same_after_compaction(mine + theirs)
        self.assertEqual(self.item(rows, mine), item)

    def test_a_clear_whose_value_is_gone_leaves_the_conflict_open(self):
        """The later snapshot replaces the title that cleared the conflict."""
        shared = event(5, "conflict", **TITLE)
        mine, theirs = self.branches([shared, event(10, "update", title="c")],
                                     [shared, event(20, "conflict", **PRIORITY)])
        self.assertEqual(self.item(mine, theirs)["title"], "I")
        self.assertEqual(self.fields(mine, theirs), ["priority", "title"])
        self.assert_same_after_compaction(mine + theirs)

    def test_a_later_write_clears_what_both_sides_brought(self):
        mine, theirs = self.branches([event(10, "conflict", **TITLE)],
                                     [event(20, "conflict", **PRIORITY)])
        rows = mine + theirs + [event(700, "update", title="c")]
        self.assertEqual(self.fields(rows), ["priority"])
        rows = self.assert_same_after_compaction(rows)
        self.assertEqual(self.fields(rows, mine, theirs), ["priority"])

    def test_old_lines_do_not_change_the_order(self):
        """`worklog resolve` takes the last open conflict on a field."""
        other = dict(TITLE, remote="c")
        first = self.compacted([self.create, event(10, "conflict", **TITLE)], 100)
        rows = self.compacted([self.create, event(5, "conflict", **other)], 200)
        both = self.compacted(first + rows, 300)
        want = self.conflicts(both)
        self.assertEqual(len(want), 2)
        self.assertEqual(self.conflicts(both, rows), want)
        self.assertEqual(self.conflicts(both, first), want)

    def test_a_closed_item_keeps_both(self):
        mine, theirs = self.branches(
            [event(10, "conflict", **TITLE)],
            [event(20, "conflict", **PRIORITY), event(30, "close", status="done")])
        self.assertEqual(self.item(mine, theirs)["status"], "done")
        self.assertEqual(self.fields(mine, theirs), ["priority", "title"])
        self.assert_same_after_compaction(mine + theirs)

    def test_a_held_late_change_stays_open(self):
        late = {"field": "late:" + at(3), "kind": "late", "change": {}}
        mine, theirs = self.branches([event(10, "conflict", **late)],
                                     [event(20, "conflict", **PRIORITY)])
        self.assertEqual(self.fields(mine, theirs), [late["field"], "priority"])

    def test_snapshots_from_0_25_3_still_replace_each_other(self):
        """They do not say what they cleared, so nothing can be told apart."""
        shared = event(5, "conflict", **TITLE)
        old = from_0_25_3(self.compacted([self.create, shared], 100))
        rows = self.compacted(old + [event(150, "update", title="c")], 200)
        self.assertEqual(self.conflicts(rows, old), [])

    def test_a_marker_that_is_not_a_list_of_ids_is_no_marker(self):
        mine, theirs = self.branches([event(10, "conflict", **TITLE)],
                                     [event(20, "conflict", **PRIORITY)])
        for bad in ("x", 7, None, {"a": 1}):
            with self.subTest(settled=bad):
                rows = [dict(row, settled=bad) if row["op"] == "snapshot" else row
                        for row in theirs]
                self.assertEqual(self.fields(mine, rows), ["priority"])
        rows = [dict(row, settled=[7, None]) if row["op"] == "snapshot" else row
                for row in theirs]
        self.assertEqual(self.fields(mine, rows), ["priority", "title"])


class TestTwoWritesThatDisagree(Logs):
    """Combine conflicts, which the fold opens itself (HH-001)."""

    def write_of(self, ms, title, actor, base):
        return dict(event(ms, "update", actor=actor, title=title),
                    base={"title": base})

    def setUp(self):
        super().setUp()
        base = self.create["ev"]
        self.ann = self.write_of(10, "ann's", "ann", base)
        self.bob = self.write_of(11, "bob's", "bob", base)
        self.cid = self.write_of(20, "cid's", "cid", base)

    def values(self, *sides):
        found = [c for c in self.conflicts(*sides) if c.get("kind") == "combine"]
        self.assertLessEqual(len(found), 1)
        return [v["value"] for c in found for v in c["values"]]

    def test_every_side_of_both_branches_is_listed_once(self):
        mine = self.compacted([self.create, self.ann, self.bob], 100)
        theirs = self.compacted([self.create, self.ann, self.cid], 200)
        self.assertEqual(sorted(self.values(mine, theirs)),
                         ["ann's", "bob's", "cid's"])
        want = self.item(mine, theirs)
        rows = self.compacted(mine + theirs, 1000)
        self.assertEqual(self.item(rows), want)
        self.assertEqual(self.item(rows, mine, theirs), want)

    def test_it_stays_beside_a_conflict_of_the_other_branch(self):
        mine = self.compacted([self.create, self.ann, self.bob], 100)
        theirs = self.compacted([self.create, event(20, "conflict", **PRIORITY)], 200)
        self.assertEqual(self.fields(mine, theirs), ["priority", "title"])

    def test_a_replaced_or_resolved_value_does_not_come_back(self):
        old = self.compacted([self.create, self.ann, self.bob], 100)
        again = self.write_of(110, "ann's second", "ann", self.ann["ev"])
        rows = self.compacted(old + [again], 200)
        self.assertEqual(self.values(rows, old), ["bob's", "ann's second"])
        choice = dict(event(210, "update", title="chosen"), resolves={"title": "ok"})
        rows = self.compacted(rows + [choice], 300)
        self.assertEqual(self.values(rows, old), [])
        self.assertEqual(self.item(rows, old)["title"], "chosen")


class TestTheMergeCommands(Logs):
    def git(self, *args):
        return subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
            cwd=self.dir, capture_output=True, text=True)

    def commit(self, rows):
        self.write(rows)
        self.git("add", "-A")
        self.assertEqual(self.git("commit", "-qm", "x").returncode, 0)

    def test_a_copy_is_not_reported_and_a_rescue_keeps_it(self):
        mine = self.compacted([self.create, event(10, "conflict", **TITLE)], 100)
        theirs = self.compacted([self.create, event(500, "conflict", **PRIORITY)], 600)
        self.write(mine + theirs)
        self.assertEqual(check_resurrection(self.todo, self.done), [])
        self.git("init", "-qb", "main")
        with open(os.path.join(self.dir, ".gitattributes"), "w") as fh:
            fh.write("*.jsonl merge=union\n")
        self.commit([self.create])
        self.git("checkout", "-qb", "feature")
        self.commit(mine)
        self.git("checkout", "-q", "main")
        self.commit(theirs)
        self.git("merge", "--no-commit", "--no-ff", "feature")
        merge_rescue(self.todo, self.done)
        item = fold([self.todo, self.done]).items["I"]
        self.assertEqual(sorted(c["field"] for c in item["_conflicts"]),
                         ["priority", "title"])


if __name__ == "__main__":
    unittest.main()
