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
        self.assertRegex(out, "pass: %s  .*\\n  closed .*\\n  approved by the "
                              "sponsor rick at 20" % self.parent)
        self.assertIn("%s  Kid: no acceptance criteria" % kid, out)
        self.wl("reopen", kid)
        self.assertIn("the subtasks changed after the close", self.audit(code=1))
        self.wl("reopen", self.parent)
        self.wl("close", self.parent, "--force", actor="rick")
        out = self.audit(code=1)
        self.assertEqual(out.count("fail: " + self.parent), 1)
        self.assertEqual(out.count("pass: " + self.parent), 1)
        self.assertIn("forced by rick", out)
        self.assertIn("no sponsor's approval", out)

    def test_an_approval_by_somebody_else_fails(self):
        self.sponsors()
        self.finished("Kid")
        self.wl("close", self.parent, "--approve", actor="rick")
        self.sponsors("[somebody]")
        self.assertIn("approved by rick, who is not a sponsor",
                      self.audit(code=1))

    def test_too_few_closes_is_not_a_pass(self):
        self.wl("close", self.task())
        self.assertIn("not finished, 19 more closes needed", self.audit(code=3))
        self.assertIn("1 more close needed", self.audit("--first", "2", code=3))

    def test_the_first_closes_since_the_start_are_counted(self):
        early, late = self.task("Early"), self.task("Late", verdict=None)
        self.wl("close", early)
        self.wl("close", late)
        self.assertNotIn("Late", self.audit("--first", "1"))
        self.assertIn("0 counted", self.audit("--since", "2099-01-01", code=3))
        self.assertIn("2 counted", self.audit("--since", "2020-01-01T00:00:00Z",
                                              code=1))

    def test_canceled_and_open_items_are_left_out(self):
        self.wl("close", self.task("Dropped"), "--status", "cancelled")
        self.task("Going")
        out = self.audit(code=3)
        self.assertNotIn("Dropped", out)
        self.assertNotIn("Going", out)

    def test_compaction_changes_no_result(self):
        self.wl("close", self.task())
        before = self.audit("--first", "1")
        self.wl("compact", "--yes")
        self.assertEqual(self.audit("--first", "1", "--since", "2020-01-01"),
                         before)

    def test_an_event_after_the_close_only_moves_a_folded_date(self):
        item = self.task()
        self.wl("close", item)
        self.wl("link", item, "--system", "github", "--key", "7")
        self.wl("compact", "--yes")
        self.assertIn("pass: " + item, self.audit("--first", "1"))

    def test_a_snapshot_with_no_through_is_dated_by_itself(self):
        """This repository's own log has done snapshots from before #284."""
        self.wl("close", self.task("Old"))
        self.wl("compact", "--yes")
        done = os.path.join(self.dir, ".work", "done.jsonl")
        with open(done, encoding="utf-8") as fh:
            rows = [json.loads(line) for line in fh]
        for row in rows:
            row.pop("through", None)
        with open(done, "w", encoding="utf-8") as fh:
            fh.writelines(json.dumps(row) + "\n" for row in rows
                          if row["op"] == "snapshot")
        for args in ((), ("--since", "2020-01-01")):
            self.assertRegex(self.audit("--first", "1", *args),
                             r"pass: \w+  Old\n  closed 20\d\d-")
        self.assertIn("0 counted", self.audit("--since", "2099-01-01", code=3))

    def test_a_reopened_close_still_counts(self):
        item = self.task(verdict=None)
        self.wl("close", item)
        self.wl("reopen", item)
        out = self.audit(code=1)
        self.assertRegex(out, "fail: %s  Good\\n.*, reopened later\\n"
                              "  no verdict" % item)
        self.checkpoint(item, evidence=(NEW, "pass"),
                        verdict=(NEW, "pass", "bea"))
        self.wl("close", item)
        out = self.audit(code=1)
        self.assertIn("2 counted", out)
        self.assertIn("pass: " + item, out)

    def test_evidence_added_after_the_close_does_not_repair_it(self):
        item = self.task(verdict=None)
        self.wl("close", item)
        self.checkpoint(item, evidence=(NEW, "pass"),
                        verdict=(NEW, "pass", "bea"))
        self.assertIn("no verdict", self.audit(code=1))

    def test_a_close_that_is_not_in_the_log_is_named(self):
        item = "01J8X0M2QQ4T7N0B6V5C3D2E1F"
        with open(os.path.join(self.dir, ".work", "todo.jsonl"), "a",
                  encoding="utf-8") as fh:
            fh.write(json.dumps({"ev": item, "item": item, "op": "create",
                                 "ts": "t", "actor": "a", "set": {
                                     "title": "Born done", "status": "done",
                                     "level": "task"}}) + "\n")
        self.assertIn("Born done: no acceptance criteria", self.audit(code=3))

    def test_this_repository_s_own_logs_can_be_audited(self):
        root = os.path.join(HERE, "..")
        work = [os.path.join(root, ".work", name + ".jsonl")
                for name in ("todo", "done", "archive")]
        harness = os.path.join(root, "docs", "harness-handoff",
                               "roadmap-work", "todo.jsonl")
        for paths in (work, [harness], work + [harness]):
            lines, code = close_audit.run(paths, ["rick"], target=5000)
            self.assertIn(code, (close_audit.FAILED, close_audit.NOT_FINISHED))
            self.assertIn("Result: ", lines[-1])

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
                self.assertIn(words, self.audit(*args, code=2))


if __name__ == "__main__":
    unittest.main()
