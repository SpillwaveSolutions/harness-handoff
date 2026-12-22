#!/usr/bin/env python3
"""HH-S-019 and HH-S-020 (FR-019, FR-020; #22, #23, #75 to #78).

`worklog review` shows a reviewer the evidence for the revision under
review. `worklog readiness` shows the sponsor every subtask before a
parent's close.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
import readiness  # noqa: E402

NEW = "a41c0d20" + "1" * 32
OLD = "8996527e" + "0" * 32
URL = "https://github.com/SpillwaveSolutions/harness-handoff/commit/"


class Workspace(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="worklog-readiness-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        os.makedirs(os.path.join(self.dir, ".work"))
        self.wl_path = os.path.join(ROOT, "bin", "wiki-ticket", "worklog")
        self.parent = self.wl("add", "Ship resume check", "--level", "story")

    def run_wl(self, *args, actor="ada"):
        return subprocess.run(
            [sys.executable, self.wl_path, "--actor", actor, *args],
            cwd=self.dir, capture_output=True, text=True,
            env=dict(os.environ, WORKLOG_NO_SESSION_WARN="1"))

    def wl(self, *args, actor="ada"):
        p = self.run_wl(*args, actor=actor)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return p.stdout.strip()

    def log(self):
        with open(os.path.join(self.dir, ".work", "todo.jsonl"),
                  encoding="utf-8") as fh:
            return fh.read()

    def child(self, title, parent=None):
        return self.wl("add", title, "--parent", parent or self.parent)

    def checkpoint(self, item, sha=NEW, evidence=None, verdict=None):
        """evidence: (revision, result). verdict: (revision, result, by)."""
        args = ["checkpoint", item, "--url", URL + sha, "--sha", sha,
                "--baseline-revision", sha, "--baseline-command", "pytest",
                "--baseline-result", "green", "--next-action", "ask for review",
                "--override-gate", "test fixture"]
        if evidence:
            args += ["--evidence-check", "pytest", "--evidence-revision",
                     evidence[0], "--evidence-result", evidence[1]]
        if verdict:
            args += ["--verdict-kind", "verdict", "--verdict-revision",
                     verdict[0], "--verdict-result", verdict[1],
                     "--verdict-by", verdict[2]]
        self.wl(*args)

    def finished(self, title, **kw):
        item = self.child(title)
        kw.setdefault("evidence", (NEW, "pass"))
        kw.setdefault("verdict", (NEW, "pass", "bea"))
        self.checkpoint(item, **kw)
        self.wl("close", item)
        return item


class Review(Workspace):
    def setUp(self):
        super().setUp()
        self.item = self.child("Under review")

    def review(self, *args):
        before = self.log()
        out = self.wl("review", self.item, *args)
        self.assertEqual(self.log(), before, "review writes nothing")
        return out

    def test_evidence_from_another_revision_is_stale(self):
        self.checkpoint(self.item, evidence=(OLD, "pass"),
                        verdict=(OLD, "pass", "bea"))
        out = self.review("--revision", "a41c0d2")
        self.assertIn("Revision under review: " + NEW, out)
        self.assertIn("no evidence for a41c0d20", out)
        self.assertIn("pytest: pass at 8996527e, stale", out)
        self.assertIn("Verdict: pass by bea at 8996527e; a41c0d20 not reviewed", out)

    def test_no_evidence_names_the_revision_as_asked(self):
        self.checkpoint(self.item, sha=OLD, evidence=(OLD, "pass"))
        out = self.review("--revision", "a41c0d2")
        self.assertIn("Evidence: no evidence for a41c0d2\n", out)
        self.assertIn("The latest checkpoint is at another revision: " + OLD, out)
        self.assertIn("Verdict: no verdict", out)

    def test_current_evidence_and_the_default_revision(self):
        self.checkpoint(self.item, evidence=(NEW, "pass"),
                        verdict=(NEW, "approved", "bea"))
        out = self.review()
        self.assertIn("(the latest checkpoint's)", out)
        self.assertIn("pytest: pass at a41c0d20, current", out)
        self.assertNotIn("no evidence", out)
        self.assertIn("Verdict: approved by bea at a41c0d20", out)
        self.assertEqual(out, self.review("--revision", NEW.upper()).replace(
            NEW + "\n", NEW + " (the latest checkpoint's)\n"))

    def test_an_earlier_checkpoint_still_counts_for_its_revision(self):
        self.checkpoint(self.item, sha=OLD, evidence=(OLD, "pass"),
                        verdict=(OLD, "pass", "bea"))
        self.checkpoint(self.item, evidence=(NEW, "fail"))
        out = self.review("--revision", OLD)
        self.assertIn("pytest: pass at 8996527e, current", out)
        self.assertIn("pytest: fail at a41c0d20, stale", out)
        self.assertIn("Verdict: pass by bea at 8996527e", out)

    def test_a_name_that_is_too_short_or_ambiguous_is_refused(self):
        self.checkpoint(self.item)
        for bad in ("a41c", "not-a-sha"):
            p = self.run_wl("review", self.item, "--revision", bad)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("7 or more characters", p.stderr)
        self.checkpoint(self.item, sha="a41c0d20" + "2" * 32)
        self.checkpoint(self.item, evidence=(NEW, "pass"))
        self.checkpoint(self.item, sha="a41c0d20" + "2" * 32)
        p = self.run_wl("review", self.item, "--revision", "a41c0d2")
        self.assertIn("more than one revision", p.stderr)

    def test_no_checkpoint(self):
        self.assertIn("nothing to review yet", self.review())


class Readiness(Workspace):
    def test_every_subtask_shows_state_verdict_and_evidence(self):
        good = self.finished("Good")
        stale = self.finished("Stale", evidence=(OLD, "pass"),
                              verdict=(OLD, "pass", "bea"))
        red = self.finished("Red", evidence=(NEW, "fail"))
        open_ = self.child("Open")
        self.wl("update", open_, "--status", "in_progress")
        before = self.log()
        out = self.wl("readiness", self.parent)
        self.assertEqual(self.log(), before)
        self.assertIn("4 subtasks", out)
        parts = {i: out.split(i)[1].split("\n  0")[0]
                 for i in (good, stale, red, open_)}
        self.assertIn("State: done", parts[good])
        self.assertIn("Verdict: pass by bea at a41c0d20", parts[good])
        self.assertIn("Evidence: current at a41c0d20", parts[good])
        self.assertIn("8996527e; a41c0d20 not reviewed", parts[stale])
        self.assertIn("Evidence: stale (ran at 8996527e, not a41c0d20)", parts[stale])
        self.assertIn("Evidence: failing at a41c0d20", parts[red])
        self.assertIn("State: in progress", parts[open_])
        self.assertIn("Verdict: no verdict", parts[open_])
        self.assertIn("Evidence: none", parts[open_])

    def test_nested_and_cancelled_subtasks(self):
        middle = self.child("Middle")
        leaf = self.child("Leaf", middle)
        dropped = self.child("Dropped")
        self.wl("close", dropped, "--status", "cancelled")
        out = self.wl("readiness", self.parent)
        self.assertIn("3 subtasks", out)
        self.assertIn("Judged by its own subtasks", out)
        self.assertIn("    " + leaf, out)
        self.assertTrue(out.rstrip().endswith("State: cancelled"), out)

    def test_the_holder_cannot_review_their_own_work(self):
        item = self.wl("add", "Own work", "--parent", self.parent, "--owner", "Ada")
        self.checkpoint_as_holder(item)
        self.assertIn("the reviewer holds the work", self.wl("readiness", self.parent))

    def checkpoint_as_holder(self, item):
        self.wl("update", item, "--owner", "ada")
        self.checkpoint(item, verdict=(NEW, "pass", "Ada"))

    def test_a_parent_cycle_terminates(self):
        items = {"R": {"id": "R", "parent": "C"}, "C": {"id": "C", "parent": "R"}}
        self.assertEqual([i["id"] for _d, i, _k in readiness.subtasks(items, "R")],
                         ["C"])


if __name__ == "__main__":
    unittest.main()
