#!/usr/bin/env python3
"""Retention: compact archives old closed items, never deletes.

Plan: docs/plans/2026-08-30-retention.md
Story: 01M19XRRZ2894K7XE59RX1EAY1
"""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin", "wiki-ticket"))
import compact as compact_module  # noqa: E402
from compact import compact, _retention_config  # noqa: E402
from fold import fold, fold_events  # noqa: E402


def iso_days_ago(days):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ",
                         time.gmtime(time.time() - days * 86400))


def write_log(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for line in lines:
            fh.write(json.dumps(line) + "\n")


def read_events(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def snap(paths):
    return {iid: {k: v for k, v in i.items() if not k.startswith("_")}
            for iid, i in fold(paths).items.items()}


class RetentionBase(unittest.TestCase):
    def setUp(self):
        d = tempfile.mkdtemp(prefix="worklog-retention-")
        self.addCleanup(shutil.rmtree, d, True)
        self.work = os.path.join(d, ".work")
        os.makedirs(self.work)
        self.todo = os.path.join(self.work, "todo.jsonl")
        self.done = os.path.join(self.work, "done.jsonl")
        self.archive = os.path.join(self.work, "archive.jsonl")
        self.paths = [self.todo, self.done, self.archive]

    def seed_closed_snapshot(self, item, ts, level="task", title=None):
        """A done.jsonl snapshot already carrying the close clock in `ts`."""
        return {"ev": "01A1" + item, "ts": ts, "actor": "compactor",
                "item": item, "op": "snapshot", "through": "01A0" + item,
                "set": {"level": level, "kind": "feature",
                        "title": title or item, "status": "done",
                        "resolution": "shipped"}}

    def seed_open(self, item="OPEN"):
        return {"ev": "01A9" + item, "ts": iso_days_ago(1), "actor": "r",
                "item": item, "op": "create",
                "set": {"level": "task", "kind": "ops",
                        "title": item.lower(), "status": "todo"}}

    def compact(self):
        return compact(self.todo, self.done, self.archive)


class TestAgeEviction(RetentionBase):
    def test_old_task_moves_to_archive_and_fold_is_preserved(self):
        write_log(self.todo, [self.seed_open()])
        write_log(self.done, [
            self.seed_closed_snapshot("OLD", iso_days_ago(400), "task"),
            self.seed_closed_snapshot("NEW", iso_days_ago(10), "task"),
        ])
        before = snap(self.paths)
        self.compact()
        after = snap(self.paths)
        self.assertEqual(before, after)
        done_ids = {e.get("item") for e in read_events(self.done) if e.get("item")}
        arch_ids = {e.get("item") for e in read_events(self.archive) if e.get("item")}
        self.assertIn("OLD", arch_ids)
        self.assertNotIn("OLD", done_ids)
        self.assertIn("NEW", done_ids)
        self.assertNotIn("NEW", arch_ids)
        self.assertIn("OPEN", fold([self.todo]).items)

    def test_epic_200_days_old_stays_in_done(self):
        write_log(self.todo, [self.seed_open()])
        write_log(self.done, [self.seed_closed_snapshot("EP", iso_days_ago(200), "epic")])
        self.compact()
        done_ids = {e.get("item") for e in read_events(self.done) if e.get("item")}
        self.assertIn("EP", done_ids)
        self.assertFalse(os.path.exists(self.archive) and read_events(self.archive))

    def test_unparseable_ts_is_not_evicted(self):
        write_log(self.todo, [self.seed_open()])
        write_log(self.done, [self.seed_closed_snapshot("BAD", "not-a-date", "task")])
        self.compact()
        done_ids = {e.get("item") for e in read_events(self.done) if e.get("item")}
        self.assertIn("BAD", done_ids)


class TestArchivedPrerequisiteInRoadmap(RetentionBase):
    """Compaction archives a shipped prerequisite; the roadmap still resolves it."""

    def test_archived_prerequisite_does_not_block(self):
        from render_roadmap import render
        waiter = self.seed_open("WAITER")
        waiter["set"].update({"priority": "P2", "depends_on": ["OLDDEP"]})
        write_log(self.todo, [waiter])
        write_log(self.done, [self.seed_closed_snapshot("OLDDEP", iso_days_ago(400))])
        self.compact()
        self.assertIn("OLDDEP", {e.get("item") for e in read_events(self.archive)})
        self.assertNotIn("OLDDEP", fold([self.todo, self.done]).items)
        out = render([self.todo, self.done], archive_paths=[self.archive])
        self.assertIn("0 blocked", out)
        self.assertNotIn("OLDDEP", out)
        stale = render([self.todo, self.done], archive_paths=())
        self.assertIn("OLDDEP (missing)", stale)


class TestFifoCap(RetentionBase):
    def test_cap_archives_oldest_parseable_first(self):
        cfg = os.path.join(self.work, "config.yml")
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write("retention:\n  task_days: 36500\n  cap: 2\n")
        events = [
            self.seed_closed_snapshot("A", iso_days_ago(80), "task"),
            self.seed_closed_snapshot("B", iso_days_ago(40), "task"),
            self.seed_closed_snapshot("C", iso_days_ago(10), "task"),
        ]
        write_log(self.todo, [self.seed_open()])
        write_log(self.done, events)
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        done_ids = {e.get("item") for e in read_events(self.done) if e.get("item")}
        arch_ids = {e.get("item") for e in read_events(self.archive) if e.get("item")}
        self.assertIn("A", arch_ids)
        self.assertNotIn("A", done_ids)
        self.assertEqual(done_ids & {"B", "C"}, {"B", "C"})


class TestReopenFromArchive(RetentionBase):
    def test_reopen_prunes_archive_and_item_is_open(self):
        write_log(self.todo, [self.seed_open("KEEP")])
        write_log(self.done, [self.seed_closed_snapshot("OLD", iso_days_ago(400), "task")])
        self.compact()
        self.assertIn("OLD", {e.get("item") for e in read_events(self.archive)})
        with open(self.todo, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({
                "ev": "01ZREOPENOLD", "ts": iso_days_ago(0),
                "actor": "r", "item": "OLD", "op": "reopen",
                "set": {"status": "todo"},
            }) + "\n")
        self.compact()
        self.assertIn("OLD", fold([self.todo]).items)
        self.assertEqual(fold([self.todo]).items["OLD"]["status"], "todo")
        arch_ids = {e.get("item") for e in read_events(self.archive) if e.get("item")}
        self.assertNotIn("OLD", arch_ids)


class TestNeverDeletes(RetentionBase):
    def test_the_cost_of_pruning_stays_under_its_limit(self):
        """Pruning folds an item once for each spare line and once more, and
        each fold reads that item's own lines and one compaction mark. More
        items and more marks must not make one item cost more."""
        def snapshot(item, n):
            row = self.seed_closed_snapshot(item, iso_days_ago(400 - n))
            row["set"]["close_results"] = [
                {"ev": "01A00", "kind": "none", "against": []}]
            return dict(row, ev=row["ev"] + str(n), judged=True,
                        through=row["through"] + str(n))

        def mark(n):
            return {"ev": "01A2%04d" % n, "op": "compact", "actor": "c",
                    "ts": iso_days_ago(1), "through": "01A0%04d" % n}

        def events_read(items, marks, copies=4):
            rows = [snapshot("I%03d" % i, n)
                    for i in range(items) for n in range(copies)]
            text = "".join(json.dumps(r) + "\n"
                           for r in rows + [mark(n) for n in range(marks)])
            read = []

            def counted(events):
                read.append(len(events))
                return fold_events(events)
            with mock.patch.object(compact_module, "fold_events", counted):
                left = compact_module._prune_archive_text(
                    text, set(), "archive", others=[mark(marks)])
            self.assertEqual(len(left.splitlines()), items + marks)
            self.assertLessEqual(len(read), items * copies)
            self.assertLessEqual(sum(read), items * copies * (copies + 1))
            return sum(read)
        small = events_read(20, 10)
        self.assertEqual(events_read(20, 2000), small)
        self.assertEqual(events_read(200, 10), small * 10)

    def test_archive_is_union_merge(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, ".gitattributes"), encoding="utf-8") as fh:
            self.assertIn(".work/archive.jsonl merge=union", fh.read())

    def test_archived_item_still_showable_via_archive_fold(self):
        write_log(self.todo, [self.seed_open()])
        write_log(self.done, [self.seed_closed_snapshot("OLD", iso_days_ago(400), "task")])
        self.compact()
        self.assertIn("OLD", fold(self.paths).items)
        self.assertEqual(fold(self.paths).items["OLD"]["status"], "done")
        self.assertNotIn("OLD", fold([self.todo, self.done]).items)


def _ids(path):
    return {e.get("item") for e in read_events(path) if e.get("item")}


def _lines_for(path, item):
    return [e for e in read_events(path) if e.get("item") == item]


class TestArchiveStability(RetentionBase):
    """P0 (v0.24.10 review): an archived item must not come back into
    done.jsonl on the next active night, and the archive must not grow."""

    def test_archived_item_stays_archived_across_active_nights(self):
        write_log(self.todo, [self.seed_open("OPEN1")])
        write_log(self.done, [self.seed_closed_snapshot("OLD", iso_days_ago(400), "task")])
        self.compact()
        self.assertIn("OLD", _ids(self.archive))
        self.assertNotIn("OLD", _ids(self.done))
        with open(self.archive, encoding="utf-8") as fh:
            archive_bytes = fh.read()
        for n in (2, 3):
            with open(self.todo, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(self.seed_open("OPEN%d" % n)) + "\n")
            before = snap(self.paths)
            self.compact()
            self.assertEqual(before, snap(self.paths))
            self.assertNotIn("OLD", _ids(self.done), "cycle %d re-snapshotted OLD" % n)
            self.assertEqual(len(_lines_for(self.archive, "OLD")), 1)
            with open(self.archive, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), archive_bytes)


class TestCapCountsDoneOnly(RetentionBase):
    def test_archived_items_do_not_consume_cap_slots(self):
        cfg = os.path.join(self.work, "config.yml")
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write("retention:\n  task_days: 36500\n  cap: 3\n")
        write_log(self.archive, [self.seed_closed_snapshot("A%d" % i, iso_days_ago(500), "task")
                                 for i in range(5)])
        write_log(self.todo, [self.seed_open()])
        write_log(self.done, [self.seed_closed_snapshot("B", iso_days_ago(40), "task"),
                              self.seed_closed_snapshot("C", iso_days_ago(10), "task")])
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        self.assertEqual(_ids(self.done) & {"B", "C"}, {"B", "C"})
        self.assertEqual(len(read_events(self.archive)), 5)


class TestUnparseableNeverCapped(RetentionBase):
    def test_cap_zero_keeps_unparseable_ts(self):
        cfg = os.path.join(self.work, "config.yml")
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write("retention:\n  task_days: 36500\n  cap: 0\n")
        write_log(self.todo, [self.seed_open()])
        write_log(self.done, [self.seed_closed_snapshot("BAD", "not-a-date", "task"),
                              self.seed_closed_snapshot("GOOD", iso_days_ago(10), "task")])
        self.compact()
        self.assertIn("BAD", _ids(self.done))
        self.assertNotIn("BAD", _ids(self.archive))
        self.assertIn("GOOD", _ids(self.archive))


class TestParentVeto(RetentionBase):
    def _story(self, ts):
        e = self.seed_closed_snapshot("ST", ts, "story")
        e["set"]["parent"] = "EP"
        return e

    def test_live_child_pins_parent_until_the_child_leaves(self):
        cfg = os.path.join(self.work, "config.yml")
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write("retention:\n  epic_days: 0\n  story_days: 36500\n")
        write_log(self.todo, [self.seed_open("OPEN1")])
        write_log(self.done, [self.seed_closed_snapshot("EP", iso_days_ago(5), "epic"),
                              self._story(iso_days_ago(5))])
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        self.assertIn("EP", _ids(self.done))
        self.assertIn("ST", _ids(self.done))
        self.assertFalse(os.path.exists(self.archive) and read_events(self.archive))
        # The story ages out: the epic goes with it, not before it.
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write("retention:\n  epic_days: 0\n  story_days: 0\n")
        with open(self.todo, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(self.seed_open("OPEN2")) + "\n")
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        self.assertEqual(_ids(self.archive) & {"EP", "ST"}, {"EP", "ST"})
        self.assertFalse(_ids(self.done) & {"EP", "ST"})


class TestUpdateAfterArchive(RetentionBase):
    def test_reclosed_item_keeps_one_snapshot_in_done_and_none_in_archive(self):
        write_log(self.todo, [self.seed_open("KEEP")])
        write_log(self.done, [self.seed_closed_snapshot("OLD", iso_days_ago(400), "task")])
        self.compact()
        self.assertIn("OLD", _ids(self.archive))
        with open(self.todo, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ev": "01ZZOLD1REOPEN", "ts": iso_days_ago(0), "actor": "r",
                                 "item": "OLD", "op": "reopen", "set": {"status": "todo"}}) + "\n")
            fh.write(json.dumps({"ev": "01ZZOLD2CLOSE", "ts": iso_days_ago(0), "actor": "r",
                                 "item": "OLD", "op": "close",
                                 "set": {"status": "done", "resolution": "wontfix"}}) + "\n")
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        self.assertEqual(len(_lines_for(self.done, "OLD")), 1)
        self.assertNotIn("OLD", _ids(self.archive))
        self.assertEqual(fold(self.paths).items["OLD"]["resolution"], "wontfix")


class TestArchiveDedupeByItem(RetentionBase):
    def test_older_duplicate_snapshot_is_dropped_newest_wins(self):
        first = self.seed_closed_snapshot("DUP", iso_days_ago(500), "task", title="first")
        second = self.seed_closed_snapshot("DUP", iso_days_ago(300), "task", title="second")
        second["ev"] = "01A2DUP"
        second["through"] = "01A1DUP"
        # Without the stamp each one says that it may have hidden a close, and
        # then both stay (fold.py, close results, rules 1 and 4).
        for snapshot in (first, second):
            snapshot["judged"] = True
            snapshot["set"]["close_results"] = [
                {"ev": "01A0DUP", "kind": "unrecorded"}]
        write_log(self.archive, [first, second])
        write_log(self.todo, [self.seed_open()])
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        lines = _lines_for(self.archive, "DUP")
        self.assertEqual([e["ev"] for e in lines], ["01A2DUP"])
        self.assertEqual(fold(self.paths).items["DUP"]["title"], "second")

    def test_two_snapshots_from_an_older_version_both_stay(self):
        """Each may have hidden a close of its own, so neither is spare."""
        first = self.seed_closed_snapshot("DUP", iso_days_ago(500), "task")
        second = dict(first, ev="01A2DUP", through="01A1DUP")
        write_log(self.archive, [first, second])
        write_log(self.todo, [self.seed_open()])
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        self.assertEqual([e["ev"] for e in _lines_for(self.archive, "DUP")],
                         ["01A1DUP", "01A2DUP"])
        self.assertEqual(
            [r["ev"] for r in fold(self.paths).items["DUP"]["close_results"]],
            ["01A0DUP", "01A1DUP"])

    def test_a_late_event_between_two_snapshots_after_one_was_dropped(self):
        """A branch that merges after the compaction changes the item in the
        same way as one that merged before it."""
        first = self.seed_closed_snapshot("DUP", iso_days_ago(500), "task")
        first["judged"] = True
        first["set"]["close_results"] = [{"ev": "01A0DUP", "kind": "unrecorded"}]
        second = dict(first, ev="01A4DUP", through="01A3DUP")
        late = {"ev": "01A2DUP", "ts": iso_days_ago(400), "actor": "r",
                "item": "DUP", "op": "reopen"}
        found = []
        for compact_first in (False, True):
            write_log(self.archive, [first, second])
            write_log(self.done, [])
            write_log(self.todo, [self.seed_open()])
            if compact_first:
                self.compact()
                self.assertEqual(len(_lines_for(self.archive, "DUP")), 1)
            with open(self.todo, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(late) + "\n")
            found.append(fold(self.paths).items["DUP"])
        self.assertEqual(found[0], found[1])


class TestCorruptArchiveLine(RetentionBase):
    def test_a_line_that_the_fold_skips_stays_and_stops_nothing(self):
        odd = [{"op": "snapshot", "item": "OLD"}, {"ev": "01A2X", "op": "update"},
               {"ev": "01A2Y", "item": "OLD"}, {"note": "x"}]
        write_log(self.archive, odd + [
            self.seed_closed_snapshot("OLD", iso_days_ago(500), "task")])
        write_log(self.todo, [self.seed_open()])
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        with open(self.archive, encoding="utf-8") as fh:
            kept = [json.loads(line) for line in fh]
        self.assertEqual([e for e in odd if e in kept], odd)

    def test_garbage_line_is_dropped_with_a_warning(self):
        write_log(self.archive, [self.seed_closed_snapshot("OLD", iso_days_ago(500), "task")])
        with open(self.archive, "a", encoding="utf-8") as fh:
            fh.write("{this is not json\n")
        write_log(self.todo, [self.seed_open()])
        before = snap(self.paths)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.compact()
        self.assertEqual(before, snap(self.paths))
        self.assertIn("dropping unparseable line", err.getvalue())
        with open(self.archive, encoding="utf-8") as fh:
            for line in fh:
                json.loads(line)
        self.assertIn("OLD", _ids(self.archive))


class TestConfigWarnings(unittest.TestCase):
    def test_ignored_values_warn_and_keep_defaults(self):
        d = tempfile.mkdtemp(prefix="worklog-retention-cfg-")
        self.addCleanup(shutil.rmtree, d, True)
        cfg = os.path.join(d, "config.yml")
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write("retention:\n  task_days: -5\n  story_days: 1.5\n"
                     "  nested:\n    cap: 7\n  bogus: 3\n  cap: 0\n")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            ages, cap = _retention_config(cfg)
        self.assertEqual(ages["task"], 90)
        self.assertEqual(ages["story"], 180)
        self.assertEqual(cap, 0)
        out = err.getvalue()
        for key in ("task_days", "story_days", "bogus"):
            self.assertIn("retention.%s" % key, out)
        self.assertNotIn("retention.cap", out)


if __name__ == "__main__":
    unittest.main()
