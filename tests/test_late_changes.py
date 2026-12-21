#!/usr/bin/env python3
"""HH-S-017 (#20; tasks #71, #72) and US-040 (#117). Late changes.

Design: docs/harness-handoff/design/parallel-safety.md, section Combine. A
change that arrives after compaction lands on an item that is still open,
with its author. If the item has since closed, archived or not, the change
is not applied: it waits as a decision naming the item, the change, and the
author. Archive history stays (C-004).
"""
import json
import os
import shutil
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_combine  # noqa: E402
from test_combine import run, fold  # noqa: E402

import compact  # noqa: E402  (bin/wiki-ticket is on the path via test_combine)


class Late(unittest.TestCase):
    setUp = test_combine.Workspace.setUp
    ok = test_combine.Workspace.ok
    worker = test_combine.Workspace.worker
    log = test_combine.Workspace.log
    text = test_combine.Workspace.text
    combine = test_combine.Workspace.combine

    def paths(self):
        w = os.path.join(self.coord, ".work")
        return [os.path.join(w, n) for n in ("todo.jsonl", "done.jsonl", "archive.jsonl")]

    def state(self):
        r = fold.fold(self.paths())
        return r, r.items[self.item]

    def git(self, *args):
        import subprocess
        subprocess.run(["git", *args], cwd=self.coord, check=True,
                       capture_output=True)

    def compact(self):
        # The coordinator's log is committed before it is compacted, as it
        # is in a real repo; the history is how combine knows what it held.
        self.git("init", "-q")
        self.git("add", ".work")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.com",
                 "commit", "-q", "--no-verify", "-m", "log")
        self.ok(self.coord, "rick", "compact", "--yes")

    def late_title(self):
        """A worker renames the parent, then the coordinator moves on and
        compacts past the time the worker wrote it."""
        w = self.worker("w1")
        self.ok(w, "worker-1", "update", self.item, "--title", "From weeks ago")
        self.ok(self.coord, "rick", "update", self.item, "--priority", "P1")
        return w

    def test_a_late_change_to_an_open_item_lands_with_its_author(self):
        w = self.late_title()
        self.compact()
        p = self.combine(("worker-1", w))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("title: 'From weeks ago', by worker-1 at ", p.stdout)
        self.assertIn("(a late change, applied)", p.stdout)
        r, item = self.state()
        self.assertEqual(item["title"], "From weeks ago")
        self.assertEqual(item["priority"], "P1")
        last = json.loads(self.text(self.coord).splitlines()[-1])
        self.assertEqual(last["actor"], "worker-1")
        self.assertIn("rescued_from", last)

    def test_after_compaction_without_git_history_nothing_is_combined(self):
        w = self.late_title()
        self.ok(self.coord, "rick", "compact", "--yes")
        before = self.text(self.coord)
        p = self.combine(("worker-1", w))
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("nothing combined: a change sorts below this log's "
                      "compaction", p.stderr)
        self.assertEqual(self.text(self.coord), before)

    def test_without_compaction_the_change_is_an_ordinary_one(self):
        w = self.late_title()
        p = self.combine(("worker-1", w))
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertNotIn("late change", p.stdout)
        self.assertEqual(self.state()[1]["title"], "From weeks ago")

    def held(self, archive=False):
        w = self.late_title()
        self.ok(self.coord, "rick", "close", self.item)
        if archive:
            self.compact()
            work = os.path.join(self.coord, ".work")
            shutil.move(os.path.join(work, "done.jsonl"),
                        os.path.join(work, "archive.jsonl"))
        before = self.state()[1]["title"]
        p = self.combine(("worker-1", w))
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("is closed: a late change is held for a decision, not "
                      "applied: title='From weeks ago', by worker-1 at ", p.stdout)
        r, item = self.state()
        self.assertEqual(item["title"], before)
        self.assertEqual(item["status"], "done")
        (iid, c), = r.conflicts()
        self.assertEqual((c["kind"], c["by"]), ("late", "worker-1"))
        return c

    def test_a_late_change_to_a_closed_item_is_held_as_a_decision(self):
        self.held()

    def test_a_late_change_to_an_archived_item_is_held_too(self):
        # #117: the archive is read like done; nothing is applied or dropped.
        self.held(archive=True)

    def test_combining_again_does_not_hold_it_twice(self):
        self.held()
        p = self.combine(("worker-1", self.worker_path()))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(len(self.state()[0].conflicts()), 1)

    def worker_path(self):
        return os.path.join(self.root, "w1")

    def test_a_decision_needs_a_reason(self):
        c = self.held()
        before = self.text(self.coord)
        p = run(self.coord, "rick", "resolve", self.item, "--field", c["field"])
        self.assertIn("give a reason", p.stderr)
        self.assertEqual(self.text(self.coord), before)

    def test_applying_the_change_writes_it_and_records_the_decision(self):
        c = self.held()
        out = self.ok(self.coord, "rick", "resolve", self.item, "--field",
                      c["field"], "--reason", "the rename was right", "--apply")
        self.assertIn("applied, by rick: the rename was right", out)
        r, item = self.state()
        self.assertEqual(item["title"], "From weeks ago")
        self.assertEqual(item["status"], "done")
        self.assertEqual(r.conflicts(), [])
        (res,) = item["conflict_resolutions"]
        self.assertEqual((res["value"], res["by"], res["values"][0]["by"]),
                         ("applied", "rick", "worker-1"))

    def test_leaving_the_change_out_records_the_decision(self):
        c = self.held()
        self.ok(self.coord, "rick", "resolve", self.item, "--field", c["field"],
                "--reason", "superseded")
        r, item = self.state()
        self.assertEqual(item["title"], "Parent")
        self.assertEqual(item["conflict_resolutions"][0]["value"], "not applied")
        self.assertEqual(r.conflicts(), [])

    def test_a_held_status_change_cannot_be_applied(self):
        w = self.worker("w1")
        self.ok(w, "worker-1", "update", self.item, "--status", "in_progress")
        self.ok(self.coord, "rick", "close", self.item)
        self.combine(("worker-1", w))
        (iid, c), = self.state()[0].conflicts()
        p = run(self.coord, "rick", "resolve", self.item, "--field", c["field"],
                "--reason", "x", "--apply")
        self.assertIn("reopen it first", p.stderr)

    def test_an_unknown_held_change_is_refused(self):
        p = run(self.coord, "rick", "resolve", self.item, "--field", "late:nope",
                "--reason", "x")
        self.assertIn("no held change late:nope", p.stderr)

    def test_the_roadmap_lists_the_held_change(self):
        self.held()
        self.ok(self.coord, "rick", "roadmap-render")
        with open(os.path.join(self.coord, "docs", "roadmap.md"), encoding="utf-8") as fh:
            self.assertIn("a late change by worker-1 reached this closed item "
                          "and is held, not applied", fh.read())


    def test_the_roadmap_lists_a_held_change_to_an_archived_item(self):
        self.held(archive=True)
        self.ok(self.coord, "rick", "roadmap-render")
        with open(os.path.join(self.coord, "docs", "roadmap.md"), encoding="utf-8") as fh:
            self.assertIn("a late change by worker-1 reached this closed item "
                          "and is held, not applied", fh.read())

    def test_a_change_made_after_the_close_races_it(self):
        # Not late: it was made after the close, so last-writer-wins holds.
        self.ok(self.coord, "rick", "close", self.item)
        w = self.worker("w1")
        self.ok(w, "worker-1", "update", self.item, "--title", "After the close")
        p = self.combine(("worker-1", w))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        r, item = self.state()
        self.assertEqual(item["title"], "After the close")
        self.assertEqual(r.conflicts(), [])

    def test_a_decision_made_on_a_worker_is_not_held_again(self):
        c = self.held()
        w2 = self.worker("w2")
        self.ok(w2, "worker-2", "resolve", self.item, "--field", c["field"],
                "--reason", "superseded")
        p = self.combine(("worker-2", w2))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        r, item = self.state()
        self.assertEqual(r.conflicts(), [])
        self.assertEqual(item["conflict_resolutions"][0]["reason"], "superseded")

    def test_a_worker_decision_without_a_reason_is_refused(self):
        c = self.held()
        w2 = self.worker("w2")
        with open(self.log(w2), "a", encoding="utf-8") as fh:
            fh.write(json.dumps({
                "ev": "01ZZZZZZZZZZZZZZZZZZZZZZZZ", "ts": "t", "actor": "w",
                "item": self.item, "op": "update",
                "decides": {c["ev"]: {"applied": False, "reason": " "}}}) + "\n")
        before = self.text(self.coord)
        p = self.combine(("worker-2", w2))
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("has a decision on", p.stderr)
        self.assertEqual(self.text(self.coord), before)

    def test_a_shallow_clone_does_not_combine(self):
        import subprocess
        w = self.late_title()
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.com",
                 "commit", "-q", "--no-verify", "-m", "one")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.com",
                 "commit", "-q", "--no-verify", "--allow-empty", "-m", "two")
        shallow = os.path.join(self.root, "shallow")
        subprocess.run(["git", "clone", "-q", "--depth", "1",
                        "file://" + self.coord, shallow], check=True,
                       capture_output=True)
        p = run(shallow, "rick", "combine", "worker-1=" + self.log(w))
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("shallow clone", p.stderr)


class MergeCheckReadsTheArchive(unittest.TestCase):
    """#117: compact.py read only todo and done, so a late line for an
    archived item passed the merge check and the fold dropped it."""

    def setUp(self):
        import tempfile
        self.dir = tempfile.mkdtemp(prefix="worklog-archive-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)

    def write(self, name, events):
        with open(os.path.join(self.dir, name), "w", encoding="utf-8") as fh:
            for e in events:
                fh.write(json.dumps(e) + "\n")
        return os.path.join(self.dir, name)

    def test_a_late_line_for_an_archived_item_is_reported(self):
        item = "01ARCHIVEDITEM000000000000"
        todo = self.write("todo.jsonl", [
            {"ev": "01K00000000000000000000005", "op": "compact",
             "through": "01K00000000000000000000004", "item": "", "actor": "c",
             "ts": "t"},
            {"ev": "01K00000000000000000000002", "op": "update", "item": item,
             "actor": "w", "ts": "t", "set": {"title": "late"}}])
        done = self.write("done.jsonl", [])
        self.write("archive.jsonl", [
            {"ev": "01K00000000000000000000004", "op": "snapshot", "item": item,
             "through": "01K00000000000000000000004", "actor": "c", "ts": "t",
             "set": {"title": "t", "status": "done"}}])
        problems = compact.check_resurrection(todo, done)
        self.assertEqual(len(problems), 1, problems)

    def test_closed_items_counts_the_archive(self):
        item = "01ARCHIVEDITEM000000000000"
        archive = self.write("archive.jsonl", [
            {"ev": "01K00000000000000000000004", "op": "snapshot", "item": item,
             "actor": "c", "ts": "t", "set": {"title": "t", "status": "done"}}])
        self.assertEqual(compact._closed_items([[]], archive), {item})

    def test_late_decision_keeps_the_change_and_author(self):
        held = compact.late_decision({"ev": "01K00000000000000000000002",
                                      "op": "update", "item": "X", "actor": "w",
                                      "ts": "then", "set": {"title": "late"}})
        self.assertEqual(held["op"], "conflict")
        self.assertEqual(held["set"]["field"], "late:01K00000000000000000000002")
        self.assertEqual(held["set"]["change"], {"set": {"title": "late"}})
        self.assertEqual((held["set"]["by"], held["set"]["at"]), ("w", "then"))


if __name__ == "__main__":
    unittest.main()
