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
import compact as compact_module  # noqa: E402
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


def dumps(value):
    return json.dumps(value, sort_keys=True)


def read_rows(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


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
        return read_rows(self.todo) + read_rows(self.done)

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

    def test_a_copy_that_no_compaction_saw_does_not_reopen_the_conflict(self):
        """It comes back for the first time after later compactions."""
        rows = [self.create, event(5, "conflict", **TITLE)]
        rows = self.compacted(rows, 20) + [event(50, "update", title="c")]
        for copy in (oldest(60000, TITLE), oldest(60000, TITLE, equal_before=0)):
            now = rows
            for ms in (100, 200, 300):
                with self.subTest(copy=copy.get("equal_before"), before=ms):
                    self.assertEqual(self.conflicts(now, [copy]), [])
                now = self.compacted(now, ms)
            # The same conflict can be recorded again, and compacted.
            again = now + [event(400, "conflict", **TITLE)]
            self.assertEqual(self.conflicts(again), [TITLE])
            again = self.compacted(again, 500)
            self.assertEqual(self.conflicts(again, [copy]), [TITLE])

    def test_counted_copies_are_hidden_one_by_one(self):
        """One of two equal conflicts was cleared here. The other is new."""
        rows = self.compacted([self.create, event(5, "conflict", **TITLE)], 20)
        rows = self.compacted(rows + [event(50, "update", title="c")], 100)
        copies = [oldest(60000 + n, TITLE, equal_before=n % 2) for n in range(4)]
        self.assertEqual(self.conflicts(rows, copies[:1]), [])
        self.assertEqual(self.conflicts(rows, copies[:2]), [TITLE])
        self.assertEqual(self.conflicts(rows, copies), [TITLE])
        rows = self.compacted(rows + copies, 200)
        self.assertEqual(self.conflicts(rows), [TITLE])
        self.assertEqual(self.conflicts(rows, copies), [TITLE])

    def test_one_conflict_in_two_snapshots_hides_one_counted_copy(self):
        """The second of two equal copies is a conflict of its own."""
        shared = event(5, "conflict", **TITLE)
        rows = (self.compacted([self.create, shared], 100)
                + self.compacted([self.create, shared], 200))
        copies = [oldest(60000 + n, TITLE, equal_before=n) for n in range(2)]
        self.assertEqual(self.conflicts(rows), [TITLE])
        self.assertEqual(self.conflicts(rows, copies[:1]), [TITLE])
        self.assertEqual(self.conflicts(rows, copies[1:]), [TITLE] * 2)
        self.assertEqual(self.conflicts(rows, copies), [TITLE] * 2)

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


    def test_one_update_can_disagree_on_two_fields(self):
        """Resolving one field closes that conflict and leaves the other."""
        base = {"title": self.create["ev"], "priority": self.create["ev"]}
        both = [dict(event(ms, "update", actor=who, title=who, priority=p), base=base)
                for ms, who, p in ((10, "ann", "P1"), (11, "bob", "P2"))]
        choice = dict(event(20, "update", title="c"), resolves={"title": "ok"})
        for open_at, resolved_at in ((100, 200), (200, 100)):
            with self.subTest(open_compacts_at=open_at):
                mine = self.compacted([self.create] + both, open_at)
                theirs = self.compacted([self.create] + both + [choice], resolved_at)
                self.assertEqual(self.fields(mine, theirs), ["priority"])
                self.assertEqual(self.fields(theirs, mine), ["priority"])
                want = self.item(mine, theirs)
                self.assertEqual(want["title"], "c")
                rows = self.compacted(mine + theirs, 1000)
                self.assertEqual(self.item(rows), want)
                self.assertEqual(self.item(rows, mine), want)

    def test_an_older_copy_joins_the_open_conflict_without_replaced_sides(self):
        """0.25.1 and 0.25.2 wrote combine copies that name no place. One comes
        back with a side that was replaced since, and one that is new here."""
        old = self.compacted([self.create, self.ann, self.bob], 100)
        again = self.write_of(110, "ann's second", "ann", self.ann["ev"])
        rows = self.compacted(old + [again], 200)
        open_now = self.conflicts(rows)[0]

        def copy(*sides, **more):
            return oldest(60000, dict(open_now, values=list(sides)), **more)
        ann, cid = ({"value": w["set"]["title"], "by": w["actor"], "at": w["ts"],
                     "ev": w["ev"]} for w in (self.ann, self.cid))
        late = copy(ann, cid)
        want = ["bob's", "ann's second", "cid's"]
        for ms in (1000, 1100):
            self.assertEqual(self.values(rows, [late]), want)
            rows = self.compacted(rows + [late], ms)
            self.assertEqual(self.values(rows), want)
        # Resolved, only a side that nobody has seen is open.
        choice = dict(event(1200, "update", title="c"), resolves={"title": "ok"})
        rows = self.compacted(rows + [choice], 1300)
        self.assertEqual(self.values(rows, [late]), [])
        new = dict(cid, ev=at(21), value="new")
        self.assertEqual(self.values(rows, [copy(ann, new)]), ["new"])
        self.assertEqual(self.values(self.compacted(rows + [copy(ann, new)], 1400)),
                         ["new"])

    def test_two_older_copies_of_one_field_become_one_conflict(self):
        """Also with no newer snapshot, and with a side that has no id."""
        def copy(ms, *sides):
            return oldest(ms, {"field": "title", "kind": "combine", "base": "I",
                               "base_ev": self.create["ev"], "values": list(sides)})
        a, b = ({"value": v, "ev": at(n)} for v, n in (("a", 3), ("b", 4)))
        rows = [self.create, copy(5, a, None), copy(6, b, {"value": "x"})]
        want = [a, None, b, {"value": "x"}]
        for ms in (100, 200):
            self.assertEqual(
                sorted(map(dumps, self.conflicts(rows)[0]["values"])),
                sorted(map(dumps, want)))
            self.assertEqual(len(self.conflicts(rows)), 1)
            rows = self.compacted(rows, ms)

    def test_a_side_with_no_id_joins_and_closes_like_the_others(self):
        """Only a line edited by hand has one."""
        rows = self.compacted([self.create, self.ann, self.bob], 100)
        open_now = self.conflicts(rows)[0]
        odd = {"value": "z"}
        copy = oldest(60000, dict(open_now, values=open_now["values"] + [odd]))
        want = ["ann's", "bob's", "z"]
        self.assertEqual(self.values(rows, [copy]), want)
        self.assertEqual(self.values(rows, [copy, dict(copy, ev=at(60001))]), want)
        joined = self.compacted(rows + [copy], 200)
        self.assertEqual(self.values(joined, [copy]), want)
        # A branch that never saw the conflict keeps every side of it.
        other = self.compacted([self.create, event(20, "conflict", **PRIORITY)], 300)
        self.assertEqual(self.values(joined, other), want)
        choice = dict(event(70000, "update", title="c"), resolves={"title": "ok"})
        closed = self.compacted(joined + [choice], 80000)
        self.assertEqual(self.values(closed, [copy], joined), [])

    def test_a_side_that_is_not_an_object_does_not_stop_the_fold(self):
        for values in ([None], [None, {"ev": at(3), "value": "x"}], None, "x"):
            odd = event(5, "conflict", field="title", kind="combine", values=values)
            rows = [self.create, odd, event(6, "update", status="blocked")]
            with self.subTest(values=values):
                self.assertEqual(self.item(rows)["status"], "blocked")
                want = self.conflicts(rows)
                self.assertEqual(len(want), 1)
                rows = self.compacted(rows, 100)
                self.assertEqual(self.conflicts(rows), want)
                self.assertEqual(
                    len(self.conflicts(rows, self.compacted(rows, 200))), 1)


class TestWhatACompactionWrites(Logs):
    def test_a_conflict_keeps_its_id_through_every_compaction(self):
        raw = event(5, "conflict", **TITLE)
        rows = [self.create, raw]
        for ms in (100, 200, 300):
            rows = self.compacted(rows, ms)
            self.assertEqual([row["conflict_id"] for row in rows
                              if row["op"] == "conflict"], [raw["ev"]])

    def test_a_conflict_with_no_id_stops_the_compaction(self):
        rows = [self.create, event(5, "conflict", **TITLE)]
        self.write(rows)
        with mock.patch("fold.FoldResult.conflict_ids", lambda *a: []), \
                mock.patch("sys.stderr") as err, self.assertRaises(SystemExit):
            compact(self.todo, self.done)
        self.assertIn("has no id", "".join(
            call.args[0] for call in err.write.call_args_list))
        self.assertEqual(self.read(), rows)

    def test_a_compaction_that_would_lose_what_is_settled_stops(self):
        rows = [self.create, event(5, "conflict", **TITLE),
                event(6, "update", title="c")]
        self.write(rows)
        real = compact_module._snapshot
        with mock.patch.object(compact_module, "_item_events",
                               lambda result, item, *a: [real(item, *a)]), \
                mock.patch("sys.stderr") as err, self.assertRaises(SystemExit):
            compact(self.todo, self.done)
        self.assertIn("settled conflicts were not preserved",
                      "".join(call.args[0] for call in err.write.call_args_list))
        self.assertEqual(self.read(), rows)

    def settled_apart(self, status):
        """Two snapshots of the item that say the same but for `settled`. The
        one that names the closed conflict is in done.jsonl or the archive."""
        shared = event(5, "conflict", **TITLE)
        rows = self.compacted([self.create, shared, event(6, "update", title="I"),
                               event(7, "update", status=status)], 100)
        knows = next(row for row in rows
                     if row["op"] == "snapshot" and row["item"] == "I")
        self.assertIn(shared["ev"], knows["settled"])
        return shared, knows, dict(knows, ev=at(101), settled=[])

    def test_an_idle_log_is_written_again_to_keep_what_is_settled(self):
        """Step 6 drops the lines of an open item from done.jsonl."""
        shared, knows, bare = self.settled_apart("blocked")
        self.write([bare])
        with open(self.done, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(knows) + "\n")
        compact(self.todo, self.done)
        self.assertNotIn("I", [row.get("item") for row in read_rows(self.done)])
        self.assertIn(shared["ev"], fold([self.todo]).settled["I"])

    def test_a_closed_item_is_written_again_when_only_settled_changed(self):
        shared, knows, bare = self.settled_apart("cancelled")
        # The line that knows is in todo.jsonl, which is rewritten.
        self.write([knows, event(900, "create", item="O", status="todo")])
        with open(self.done, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(bare) + "\n")
        compact(self.todo, self.done)
        self.assertIn(shared["ev"], fold([self.done]).settled["I"])
        size = len(read_rows(self.done))
        self.write_more(event(950, "create", item="P", status="todo"))
        compact(self.todo, self.done)
        self.assertEqual(
            len([r for r in read_rows(self.done) if r.get("item") == "I"]), 2)
        self.assertEqual(len(read_rows(self.done)), size + 1)   # the watermark

    def write_more(self, row):
        with open(self.todo, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")


class TestTheArchiveSummary(Logs):
    """`summarize-archive` moves an item with the conflict fields of its
    snapshot. The state stays the same, also after what comes later."""

    def setUp(self):
        super().setUp()
        self.archive = os.path.join(self.dir, "archive.jsonl")
        self.summary = os.path.join(self.dir, "archive-summary.md")
        # One conflict is cleared before the close, and one is still open.
        self.old = [self.create, event(5, "conflict", **TITLE)]
        self.other = [row for row in self.compacted(self.old, 50)
                      if row.get("item") == "I"]
        rows = self.old + [event(10, "conflict", **PRIORITY),
                           event(20, "update", title="c"),
                           event(30, "close", status="done")]
        self.compacted(rows, 100)
        moved = [row for row in read_rows(self.done) if row.get("item") == "I"]
        self.assertTrue(any(row.get("settled") for row in moved))
        self.assertTrue(any(row.get("conflict_id") for row in moved))
        for row in moved:
            row["ts"] = "2000-01-01T00:00:00Z"
        with open(self.archive, "w", encoding="utf-8") as fh:
            fh.writelines(json.dumps(row) + "\n" for row in moved)
        self.write([])
        self.before = self.state()
        self.assertEqual(compact_module.summarize_archive(self.archive), len(moved))
        self.assertEqual(read_rows(self.archive), [])

    def state(self):
        result = fold([self.todo, self.done, self.archive, self.summary])
        self.assertEqual(result.errors, [])
        return result.items["I"]

    def assert_open(self, *fields):
        self.assertEqual([c["field"] for c in self.state().get("_conflicts") or []],
                         list(fields))

    def test_the_move_keeps_open_and_cleared_conflicts(self):
        self.assertEqual(self.state(), self.before)
        self.assertEqual(self.before["title"], "c")
        self.assert_open("priority")

    def test_a_late_merge_does_not_reopen_the_cleared_conflict(self):
        """A branch brings back the lines from before the compaction, and the
        copy that another compaction made of them."""
        self.assertTrue(any(row["op"] == "conflict" for row in self.other))
        self.write(self.old + self.other)
        self.assertEqual(self.state(), self.before)

    def test_a_reopened_item_keeps_its_state_through_compactions(self):
        rows = [event(200, "reopen", status="todo")]
        self.write(rows)
        self.assertEqual(self.state()["status"], "todo")
        self.assert_open("priority")
        rows = self.compacted(rows, 300)
        self.assertEqual((self.state()["status"], self.state()["title"]), ("todo", "c"))
        self.assert_open("priority")
        # The open conflict is cleared, and the summary's copy stays behind.
        rows = self.compacted(rows + [event(400, "update", priority="P0")], 500)
        self.assert_open()
        # The item closes again and moves to the archive beside the summary.
        self.compacted(rows + [event(600, "close", status="done")], 700)
        self.assertEqual(self.state()["status"], "done")
        self.assertEqual(self.state()["priority"], "P0")
        self.assert_open()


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
