#!/usr/bin/env python3
"""O-004: every close cites evidence for the revision it covers. The Release 2
exit is 20 closes that all pass `worklog audit`."""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "bin", "wiki-ticket"))
import close_audit  # noqa: E402
import test_readiness as tr  # noqa: E402

NEW, OLD = tr.NEW, tr.OLD


class Audit(tr.Workspace):
    sponsors = tr.Close.sponsors

    def audit(self, *args, code=0):
        before = self.log()
        p = self.run_wl("audit", *args)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        self.assertEqual(self.log(), before, "the audit writes nothing")
        return p.stdout or p.stderr

    def task(self, title="Good", evidence=(NEW, "pass"),
             verdict=(NEW, "pass", "bea"), **kw):
        item = self.wl("add", title, "--acceptance-criteria", "It runs")
        self.checkpoint(item, evidence=evidence, verdict=verdict, **kw)
        return item

    def test_a_reviewed_task_with_current_evidence_passes(self):
        item = self.task()
        self.wl("close", item)
        out = self.audit("--first", "1")
        self.assertIn("pass: %s  Good\n" % item, out)
        self.assertIn("revision " + NEW, out)
        self.assertIn("  pass by bea at a41c0d20", out)
        self.assertIn("Result: passed", out)

    def test_each_gap_fails_and_says_why(self):
        partial = self.task("Partial", evidence=(OLD, "pass"), sha=OLD,
                            verdict=None)
        self.checkpoint(partial, evidence=(NEW, "pass"), check="lint",
                        verdict=(NEW, "pass", "bea"))
        cases = [(partial, "evidence partial at a41c0d20; pytest at 8996527e"),
                 (self.task("Bare", verdict=None), "no verdict"),
                 (self.task("Older", verdict=(OLD, "pass", "bea")),
                  "a41c0d20 not reviewed"),
                 (self.task("Rejected", verdict=(NEW, "revise", "bea")),
                  "revise by bea")]
        mine = self.task("Mine", verdict=None)
        self.wl("update", mine, "--owner", "ada")
        self.checkpoint(mine, evidence=(NEW, "pass"),
                        verdict=(NEW, "pass", "ada"))
        cases.append((mine, "the reviewer held the work"))
        for item, _why in cases:
            self.wl("close", item)
        out = self.audit(code=1)
        for item, why in cases:
            with self.subTest(why=why):
                part = out.split("fail: " + item)[1].split("\nfail:")[0]
                self.assertIn(why, part)
        self.assertIn("Result: failed, 5 of 5 closes", out)

    def test_an_override_is_a_failure(self):
        item = self.task(evidence=(NEW, "fail"))
        self.wl("close", item, "--force")
        self.assertIn("forced by ada", self.audit(code=1))

    def test_a_parent_needs_the_sponsor_and_unchanged_subtasks(self):
        self.sponsors()
        kid = self.finished("Kid")
        self.wl("close", self.parent, "--approve", actor="rick")
        out = self.audit("--first", "1")
        self.assertIn("pass: " + self.parent, out)
        self.assertIn("%s  Kid: no acceptance criteria" % kid, out)
        self.wl("reopen", kid)
        self.assertIn("the subtasks changed after the close", self.audit(code=1))
        self.wl("reopen", self.parent)
        self.wl("close", self.parent, "--force", actor="rick")
        out = self.audit(code=1)
        self.assertIn("forced by rick", out)
        self.assertIn("no sponsor's approval", out)

    def test_an_approval_by_somebody_else_fails(self):
        items = {"P": {"id": "P", "status": "done",
                       "close_approval": {"by": "ada", "digest": "x"}},
                 "K": {"id": "K", "status": "done", "parent": "P"}}
        counted, _out = close_audit.audit(items, {"P": 1}, ["rick"])
        self.assertEqual(counted[0][1], ["approved by ada, who is not a sponsor"])

    def test_too_few_closes_is_not_a_pass(self):
        self.wl("close", self.task())
        self.assertIn("not finished, 19 more closes needed", self.audit(code=2))
        self.assertIn("1 more close needed", self.audit("--first", "2", code=2))

    def test_the_first_closes_since_the_start_are_counted(self):
        early, late = self.task("Early"), self.task("Late", verdict=None)
        self.wl("close", early)
        self.wl("close", late)
        self.assertNotIn("Late", self.audit("--first", "1"))
        self.assertIn("0 counted", self.audit("--since", "2099-01-01", code=2))
        self.assertIn("2 counted", self.audit("--since", "2020-01-01T00:00:00Z",
                                              code=1))

    def test_canceled_and_open_items_are_left_out(self):
        self.wl("close", self.task("Dropped"), "--status", "cancelled")
        self.task("Going")
        out = self.audit(code=2)
        self.assertNotIn("Dropped", out)
        self.assertNotIn("Going", out)

    def test_compaction_changes_no_result(self):
        self.wl("close", self.task())
        before = self.audit("--first", "1")
        self.wl("compact", "--yes")
        self.assertEqual(self.audit("--first", "1", "--since", "2020-01-01"),
                         before)

    def test_other_logs_can_be_read_together(self):
        self.wl("close", self.task())
        other = os.path.join(self.dir, "other.jsonl")
        os.rename(os.path.join(self.dir, ".work", "todo.jsonl"), other)
        self.wl("close", self.task("Second"))
        with open(other, "a", encoding="utf-8") as fh:
            fh.write("not json\n[]\n" + json.dumps({"op": "close"}) + "\n")
        out = self.audit("--log", other, "--log", ".work/todo.jsonl",
                         "--first", "2")
        self.assertIn("2 counted", out)

    def test_bad_input_is_refused(self):
        for args, words in ((("--since", "yesterday"), "YYYY-MM-DD"),
                            (("--since", "2026-02-31"), "not a real date"),
                            (("--first", "0"), "1 or more"),
                            (("--log", "nowhere"), "no log at nowhere")):
            with self.subTest(args=args):
                self.assertIn(words, self.audit(*args, code=1))


if __name__ == "__main__":
    unittest.main()
