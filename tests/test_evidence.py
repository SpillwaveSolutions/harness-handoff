#!/usr/bin/env python3
"""HH-S-002 / #5. Mark each evidence row current or stale.

The resuming worker reads the checkpoint with `worklog show`. The words
compare each evidence revision with the checkpoint's current revision.
A match is current. Anything else is stale. No rows say
'no evidence for this revision' and invent no result.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CURRENT = "a41c0d20" + ("1" * 32)
STALE = "8996527e" + ("0" * 32)
URL = "https://github.com/SpillwaveSolutions/harness-handoff/commit/" + CURRENT


class EvidenceRead(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="worklog-evidence-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        shutil.copytree(os.path.join(ROOT, "bin"), os.path.join(self.dir, "bin"))
        os.makedirs(os.path.join(self.dir, ".work"))
        self.wl_path = os.path.join(self.dir, "bin", "wiki-ticket", "worklog")
        self.item = self.wl("add", "Resume the ticket")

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

    def log_text(self):
        path = os.path.join(self.dir, ".work", "todo.jsonl")
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def checkpoint(self, *extra):
        self.wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", CURRENT,
            "--baseline-revision", CURRENT,
            "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "read the evidence",
            *extra)

    def words(self):
        shown = json.loads(self.wl("show", self.item))
        return shown["checkpoint_words"]

    def test_evidence_for_another_revision_is_stale(self):
        self.checkpoint(
            "--evidence-check", "PR checks",
            "--evidence-result", "green",
            "--evidence-revision", STALE)
        text = self.words()
        self.assertIn("Mark: stale.", text)
        self.assertIn("Evidence: PR checks.", text)
        self.assertIn("Result: green.", text)
        self.assertIn("Revision: %s." % STALE, text)
        self.assertIn(CURRENT, text)
        self.assertNotIn("Mark: current.", text)
        self.assertNotIn("live", text.lower())

    def test_evidence_for_the_current_revision_is_current(self):
        self.checkpoint(
            "--evidence-check", "PR checks",
            "--evidence-result", "green",
            "--evidence-revision", CURRENT,
            "--evidence-check", "old run",
            "--evidence-result", "green",
            "--evidence-revision", STALE)
        text = self.words()
        self.assertIn(
            "Evidence: PR checks. Result: green. Revision: %s. Mark: current."
            % CURRENT, text)
        self.assertIn(
            "Evidence: old run. Result: green. Revision: %s. Mark: stale."
            % STALE, text)

    def test_no_evidence_is_named_and_invents_no_result(self):
        self.checkpoint()
        text = self.words()
        self.assertIn("no evidence for this revision", text)
        self.assertNotIn("Mark:", text)
        self.assertNotIn("Result:", text)
        self.assertIn("Baseline: green.", text)

    def test_a_short_evidence_revision_is_refused(self):
        before = self.log_text()
        proc = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", CURRENT,
            "--baseline-revision", CURRENT,
            "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "read the evidence",
            "--evidence-check", "PR checks",
            "--evidence-result", "green",
            "--evidence-revision", "8996527e")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("give the full revision", proc.stderr)
        self.assertEqual(self.log_text(), before)

    def test_an_unpaired_evidence_flag_is_refused(self):
        before = self.log_text()
        proc = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", CURRENT,
            "--baseline-revision", CURRENT,
            "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "read the evidence",
            "--evidence-check", "PR checks")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn(
            "name each evidence check, result, and revision", proc.stderr)
        self.assertEqual(self.log_text(), before)


if __name__ == "__main__":
    unittest.main()
