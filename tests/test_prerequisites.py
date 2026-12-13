#!/usr/bin/env python3
"""HH-S-027 / #30. A prerequisite closed long ago still counts as done.

The resuming worker reads the checkpoint with `worklog show`. Every
prerequisite is named from the fold, including one that compaction has
moved to the archive. An unfinished prerequisite is waiting on, with its
link, and the next action is not permitted.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHA = "a41c0d20" + ("1" * 32)
URL = "https://github.com/SpillwaveSolutions/harness-handoff/commit/" + SHA
LINK = "https://github.com/SpillwaveSolutions/planning-board/issues/430"


class PrerequisiteRead(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="worklog-prereq-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        shutil.copytree(os.path.join(ROOT, "bin"), os.path.join(self.dir, "bin"))
        os.makedirs(os.path.join(self.dir, ".work"))
        self.wl_path = os.path.join(self.dir, "bin", "wiki-ticket", "worklog")

    def run_wl(self, *args):
        env = dict(os.environ)
        env["WORKLOG_NO_SESSION_WARN"] = "1"
        return subprocess.run(
            [sys.executable, self.wl_path, "--actor", "ada", *args],
            cwd=self.dir, capture_output=True, text=True, env=env)

    def wl(self, *args):
        proc = self.run_wl(*args)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc.stdout.strip()

    def checkpoint(self, item):
        self.wl(
            "checkpoint", item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA,
            "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "read the prerequisites")

    def words(self, item):
        shown = json.loads(self.wl("show", item))
        return shown["checkpoint_words"]

    def link(self, item):
        self.wl("link", item, "--system", "github", "--key", "430", "--url", LINK)

    def test_a_prerequisite_closed_30_days_ago_is_done(self):
        prereq = self.wl("add", "Ship the reader")
        self.link(prereq)
        self.wl("close", prereq)
        self.wl("compact", "--yes")
        old = (datetime.now(timezone.utc) - timedelta(days=30)).strftime(
            "%Y-%m-%dT%H:%M:%SZ")
        self._age_snapshots(prereq, old)
        self._retention(task_days=1)
        self.wl("compact", "--yes")
        archive = self._read(".work/archive.jsonl")
        done = self._read(".work/done.jsonl")
        self.assertIn(prereq, archive)
        self.assertNotIn(prereq, done)
        ticket = self.wl("add", "Resume the ticket", "--depends-on", prereq)
        self.checkpoint(ticket)
        text = self.words(ticket)
        self.assertIn("Prerequisite: Ship the reader.", text)
        self.assertIn("Status: done.", text)
        self.assertIn("Link: %s." % LINK, text)
        self.assertIn("Next action: dependency-ready.", text)
        self.assertNotIn("waiting on", text)
        self.assertNotIn("not permitted", text)
        self.assertIn("Evidence: no evidence for this revision.", text)

    def test_an_unfinished_prerequisite_is_waiting_on(self):
        prereq = self.wl("add", "Ship the reader")
        self.link(prereq)
        self.wl("update", prereq, "--status", "in_progress")
        ticket = self.wl("add", "Resume the ticket", "--depends-on", prereq)
        self.checkpoint(ticket)
        text = self.words(ticket)
        self.assertIn("waiting on: Ship the reader.", text)
        self.assertIn("Link: %s." % LINK, text)
        self.assertIn("Status: in_progress.", text)
        self.assertIn("Next action: not permitted.", text)
        self.assertNotIn("dependency-ready", text)

    def test_one_open_prerequisite_blocks_a_finished_one(self):
        done_item = self.wl("add", "Ship the reader")
        self.link(done_item)
        self.wl("close", done_item)
        open_item = self.wl("add", "Write the words")
        self.wl(
            "link", open_item, "--system", "github", "--key", "431",
            "--url", "https://github.com/SpillwaveSolutions/planning-board/issues/431")
        self.wl("update", open_item, "--status", "in_progress")
        ticket = self.wl(
            "add", "Resume the ticket",
            "--depends-on", "%s,%s" % (done_item, open_item))
        self.checkpoint(ticket)
        text = self.words(ticket)
        self.assertIn("Prerequisite: Ship the reader. Status: done.", text)
        self.assertIn("waiting on: Write the words.", text)
        self.assertIn(
            "Link: https://github.com/SpillwaveSolutions/planning-board/issues/431.",
            text)
        self.assertIn("Next action: not permitted.", text)
        self.assertNotIn("dependency-ready", text)

    def test_no_checkpoint_does_not_invent_a_verdict(self):
        prereq = self.wl("add", "Ship the reader")
        self.wl("close", prereq)
        ticket = self.wl("add", "Resume the ticket", "--depends-on", prereq)
        text = self.words(ticket)
        self.assertEqual(text, "no checkpoint: ask the coordinator")
        self.assertNotIn("dependency-ready", text)
        self.assertNotIn("waiting on", text)

    def _read(self, rel):
        path = os.path.join(self.dir, rel)
        if not os.path.exists(path):
            return ""
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def _age_snapshots(self, item, when):
        path = os.path.join(self.dir, ".work", "done.jsonl")
        lines = []
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                ev = json.loads(line)
                if ev.get("item") == item and ev.get("op") == "snapshot":
                    ev["ts"] = when
                lines.append(json.dumps(ev, separators=(",", ":"),
                                        sort_keys=True))
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")

    def _retention(self, task_days):
        path = os.path.join(self.dir, ".work", "config.yml")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("retention:\n  task_days: %d\n" % task_days)


if __name__ == "__main__":
    unittest.main()
