#!/usr/bin/env python3
"""HH-S-010 / #13. See every verdict and approval with its revision.

The resuming worker reads the checkpoint with `worklog show`. A verdict
covers only the revision stored on it. The sponsor's approval of the
current revision is named. A verdict with no revision covers nothing.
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
OTHER = "c0ffee00" + ("ab" * 16)
URL = "https://github.com/SpillwaveSolutions/harness-handoff/commit/" + CURRENT


class VerdictRead(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="worklog-verdict-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        shutil.copytree(os.path.join(ROOT, "bin"), os.path.join(self.dir, "bin"))
        os.makedirs(os.path.join(self.dir, ".work"))
        self.wl_path = os.path.join(self.dir, "bin", "wiki-ticket", "worklog")
        self.item = self.wl("add", "Resume the ticket")

    def run_wl(self, *args):
        env = dict(os.environ)
        env["WORKLOG_NO_SESSION_WARN"] = "1"
        return subprocess.run(
            [sys.executable, self.wl_path, "--actor", getattr(self, "actor", "ada"), *args],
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
            "--next-action", "read the checkpoint",
            *extra)

    def words(self):
        shown = json.loads(self.wl("show", self.item))
        return shown["checkpoint_words"]

    def test_a_passing_verdict_on_an_older_revision_is_not_reviewed(self):
        self.checkpoint(
            "--verdict-kind", "verdict",
            "--verdict-by", "worker1_elon",
            "--verdict-result", "pass",
            "--verdict-revision", STALE)
        text = self.words()
        self.assertIn("verdict at 8996527e; a41c0d20 not reviewed", text)
        self.assertIn("By: worker1_elon.", text)
        self.assertIn("Result: pass.", text)
        self.assertNotIn("approved by the sponsor", text)
        self.assertIn("Evidence: no evidence for this revision.", text)

    def sponsors(self, line):
        with open(os.path.join(self.dir, ".work", "config.yml"), "w",
                  encoding="utf-8") as fh:
            fh.write("handoff:\n  sponsors: %s\n" % line)

    def approve(self, by):
        self.checkpoint(
            "--verdict-kind", "approval",
            "--verdict-by", by,
            "--verdict-result", "approved",
            "--verdict-revision", CURRENT)

    def test_the_sponsors_approval_names_the_current_revision(self):
        self.sponsors("[RichardHightower, Sponsor]")
        self.actor = "sponsor"
        self.checkpoint(
            "--verdict-kind", "approval",
            "--verdict-by", "sponsor",
            "--verdict-result", "approved",
            "--verdict-revision", CURRENT)
        text = self.words()
        self.assertIn("approved by the sponsor at a41c0d20", text)
        self.assertIn("By: sponsor.", text)
        self.assertIn("Result: approved.", text)
        self.assertNotIn("not reviewed", text)
        self.assertNotIn("revision unknown", text)

    def test_an_approval_by_a_non_sponsor_is_not_the_sponsors(self):
        # #182: an approval names the sponsor only when `by` is one.
        self.sponsors("[RichardHightower, rick]")
        self.approve("bea")
        text = self.words()
        self.assertIn("approval by bea at a41c0d20; not the sponsor.", text)
        self.assertNotIn("approved by the sponsor", text)

    def test_a_sponsor_alias_matches_in_any_case(self):
        self.sponsors("\n    - RichardHightower\n    - rick")
        self.actor = "RichardHightower"
        self.approve("RICK")
        self.assertIn("approved by the sponsor at a41c0d20", self.words())

    def test_a_worker_typing_the_sponsors_name_is_not_the_sponsors_approval(self):
        # Council F1: --verdict-by is typed by whoever writes the checkpoint.
        self.sponsors("[RichardHightower, rick]")
        self.approve("rick")  # written by ada, a worker
        text = self.words()
        self.assertNotIn("approved by the sponsor", text)
        self.assertIn("approval naming rick at a41c0d20, recorded by ada; "
                      "not verified as the sponsor's.", text)
        self.assertIn('"recorded_by":"ada","result":"approved"',
                      self.log_text())

    def test_an_unverified_sponsor_name_is_not_the_sponsor(self):
        self.sponsors("[rick]")
        self.approve("rick (unverified)")
        text = self.words()
        self.assertNotIn("approved by the sponsor", text)
        self.assertIn("not the sponsor.", text)

    def test_with_no_sponsors_configured_nobody_is_the_sponsor(self):
        self.approve("sponsor")
        text = self.words()
        self.assertIn("approval by sponsor at a41c0d20; not the sponsor.", text)
        self.assertNotIn("approved by the sponsor", text)

    def test_a_verdict_with_no_revision_covers_nothing(self):
        self.checkpoint(
            "--verdict-kind", "verdict",
            "--verdict-by", "worker1_elon",
            "--verdict-result", "pass",
            "--verdict-revision", "")
        text = self.words()
        self.assertIn("verdict: revision unknown", text)
        self.assertNotIn("approved by the sponsor", text)
        self.assertNotIn("not reviewed", text)
        self.assertNotIn(STALE, text)

    def test_an_agent_verdict_on_the_current_revision_is_not_approval(self):
        self.checkpoint(
            "--verdict-kind", "verdict",
            "--verdict-by", "worker1_elon",
            "--verdict-result", "pass",
            "--verdict-revision", CURRENT)
        text = self.words()
        self.assertIn("verdict at a41c0d20.", text)
        self.assertNotIn("approved by the sponsor", text)
        self.assertNotIn("not reviewed", text)

    def test_an_older_approval_does_not_cover_the_current_revision(self):
        self.checkpoint(
            "--verdict-kind", "approval",
            "--verdict-by", "sponsor",
            "--verdict-result", "approved",
            "--verdict-revision", STALE)
        text = self.words()
        self.assertIn("approval at 8996527e; a41c0d20 not reviewed", text)
        self.assertNotIn("approved by the sponsor at a41c0d20", text)

    def test_another_revisions_verdict_is_shown_in_full(self):
        self.checkpoint(
            "--verdict-kind", "verdict",
            "--verdict-by", "worker1_elon",
            "--verdict-result", "pass",
            "--verdict-revision", OTHER)
        text = self.words()
        self.assertIn(
            "verdict at %s; a41c0d20 not reviewed" % OTHER[:8], text)
        self.assertNotIn("approved by the sponsor", text)

    def test_no_verdict_adds_no_verdict_sentence(self):
        self.checkpoint()
        text = self.words()
        self.assertNotIn("verdict", text)
        self.assertNotIn("approved by the sponsor", text)
        self.assertIn("Evidence: no evidence for this revision.", text)
        self.assertIn("Baseline: green.", text)

    def test_a_short_verdict_revision_is_refused(self):
        before = self.log_text()
        proc = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", CURRENT,
            "--baseline-revision", CURRENT,
            "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "read the checkpoint",
            "--verdict-kind", "verdict",
            "--verdict-by", "worker1_elon",
            "--verdict-result", "pass",
            "--verdict-revision", "8996527e")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("give the full revision", proc.stderr)
        self.assertEqual(self.log_text(), before)

    def test_an_unpaired_verdict_flag_is_refused(self):
        before = self.log_text()
        proc = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", CURRENT,
            "--baseline-revision", CURRENT,
            "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "read the checkpoint",
            "--verdict-kind", "verdict")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn(
            "name each verdict kind, by, result, and revision", proc.stderr)
        self.assertEqual(self.log_text(), before)


if __name__ == "__main__":
    unittest.main()
