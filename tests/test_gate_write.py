#!/usr/bin/env python3
"""#149. A next-action write that follows a not-permitted read is refused.

Rick's decision (2026-12-17): the gate is a control, not only a report. When
the latest checkpoint's read says the next action is not permitted, a new
next action is refused unless the writer passes --override-gate with a
reason, which is logged on the record with who and when. A blocker stays
recordable, and the first checkpoint on an item has no read to follow.
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_preaction  # noqa: E402
from test_preaction import CURRENT, STALE, CLAIM, GATE, URL  # noqa: E402

LINK = "https://github.com/SpillwaveSolutions/harness-handoff/issues/149"


class GateWrite(unittest.TestCase):
    setUp = test_preaction.PreactionRead.setUp
    run_wl = test_preaction.PreactionRead.run_wl
    wl = test_preaction.PreactionRead.wl
    log_text = test_preaction.PreactionRead.log_text
    checkpoint = test_preaction.PreactionRead.checkpoint

    def claim(self):
        return ("--claim-holder", "ada", "--claim-reader", "ada",
                "--claim-match", "true", "--claim-link", CLAIM,
                "--claim-as-of", "09:45")

    def write(self, *extra, action="write the fold"):
        return self.run_wl(
            "checkpoint", self.item, "--url", URL, "--sha", CURRENT,
            "--baseline-revision", CURRENT, "--baseline-command", "pytest -q",
            "--baseline-result", "green", "--next-action", action, *extra)

    def not_permitted(self):
        self.checkpoint("--evidence-check", "PR checks",
                        "--evidence-result", "green",
                        "--evidence-revision", CURRENT,
                        "--gate-name", "sponsor review",
                        "--gate-link", GATE, "--gate-as-of", "09:45",
                        *self.claim())

    def latest(self):
        return json.loads(self.wl("show", self.item))

    def test_a_next_action_after_a_not_permitted_read_is_refused(self):
        self.not_permitted()
        before = self.log_text()
        p = self.write()
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("the gate says not permitted: record a blocker, or "
                      "pass --override-gate with a reason", p.stderr)
        self.assertEqual(self.log_text(), before)

    def test_a_blocker_after_a_not_permitted_read_is_recorded(self):
        self.not_permitted()
        self.wl("checkpoint", self.item, "--url", URL, "--sha", CURRENT,
                "--baseline-revision", CURRENT, "--baseline-command",
                "pytest -q", "--baseline-result", "red",
                "--blocker", "waiting on sponsor review",
                "--blocker-link", LINK, "--cleared-by", "rick")
        self.assertEqual(self.latest()["status"], "blocked")

    def test_the_override_records_who_when_and_why(self):
        self.not_permitted()
        p = self.write("--override-gate", "sponsor approved in chat")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("gate overridden: sponsor approved in chat", p.stderr)
        item = self.latest()
        ov = item["checkpoint_history"][-1]["gate_override"]
        self.assertEqual(ov["by"], "ada")
        self.assertEqual(ov["reason"], "sponsor approved in chat")
        self.assertTrue(ov["at"])
        self.assertIn("Gate overridden by ada at %s: sponsor approved in "
                      "chat." % ov["at"], item["checkpoint_words"])

    def test_an_override_without_a_reason_is_refused(self):
        self.not_permitted()
        before = self.log_text()
        p = self.write("--override-gate", "  ")
        self.assertIn("give a reason for --override-gate", p.stderr)
        self.assertEqual(self.log_text(), before)

    def test_a_secret_in_the_reason_is_refused(self):
        self.not_permitted()
        p = self.write("--override-gate", "token ghp_" + "A" * 36)
        self.assertIn("remove the secret", p.stderr)

    def test_a_permitted_read_needs_no_override(self):
        self.checkpoint("--evidence-check", "PR checks",
                        "--evidence-result", "green",
                        "--evidence-revision", CURRENT, *self.claim())
        p = self.write()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertNotIn("gate_override", self.latest()["checkpoint_history"][-1])

    def test_an_unneeded_override_is_not_logged(self):
        self.checkpoint("--evidence-check", "PR checks",
                        "--evidence-result", "green",
                        "--evidence-revision", CURRENT, *self.claim())
        p = self.write("--override-gate", "just in case")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertNotIn("gate_override", self.latest()["checkpoint_history"][-1])

    def test_the_first_checkpoint_has_no_read_to_follow(self):
        p = self.write("--evidence-check", "PR checks",
                       "--evidence-result", "green",
                       "--evidence-revision", STALE, *self.claim())
        self.assertEqual(p.returncode, 0, p.stderr)

    def test_stale_evidence_in_the_read_refuses_the_write(self):
        self.checkpoint("--evidence-check", "PR checks",
                        "--evidence-result", "green",
                        "--evidence-revision", STALE, *self.claim())
        self.assertNotEqual(self.write().returncode, 0)

    def test_an_older_checkpoint_without_preaction_facts_is_not_gated(self):
        self.checkpoint()
        self.assertEqual(self.write().returncode, 0)

    def test_an_unfinished_depends_on_refuses_the_write(self):
        other = self.wl("add", "Prerequisite")
        self.wl("update", self.item, "--add-depends-on", other)
        self.checkpoint()
        p = self.write()
        self.assertIn("the gate says not permitted", p.stderr)
        self.wl("close", other)
        self.assertEqual(self.write().returncode, 0)


if __name__ == "__main__":
    unittest.main()
