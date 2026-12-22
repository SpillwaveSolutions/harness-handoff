#!/usr/bin/env python3
"""HH-S-009 / #12. Show gates and a claim mismatch before acting.

The resuming worker reads the checkpoint with `worklog show`. A claim
held under another identity names both identities and the claim record.
A pending gate names itself and its link. Both carry the time they were
last brought back. That time stands alone. The next action is permitted
only when the baseline is green, the evidence is current, every
prerequisite is done, no gate is pending, and the claim matches.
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
CLAIM = "https://github.com/SpillwaveSolutions/planning-board/issues/430"
GATE = "https://github.com/SpillwaveSolutions/harness-handoff/pull/12"
PREREQ = "https://github.com/SpillwaveSolutions/harness-handoff/issues/7"


class PreactionRead(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="worklog-preaction-")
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
            "--next-action", "read the gates",
            *extra)

    def words(self):
        shown = json.loads(self.wl("show", self.item))
        return shown

    def test_a_claim_held_by_someone_else_is_named_and_not_permitted(self):
        self.checkpoint(
            "--claim-holder", "bea",
            "--claim-reader", "ada",
            "--claim-match", "false",
            "--claim-link", CLAIM,
            "--claim-as-of", "09:45")
        shown = self.words()
        text = shown["checkpoint_words"]
        claim = shown["checkpoint_history"][-1]["claim"]
        self.assertEqual(claim["holder"], "bea")
        self.assertEqual(claim["reader"], "ada")
        self.assertIs(claim["match"], False)
        self.assertEqual(claim["link"], CLAIM)
        self.assertIn("claim mismatch", text)
        self.assertIn("Holder: bea.", text)
        self.assertIn("Reader: ada.", text)
        self.assertIn(CLAIM, text)
        self.assertIn("as of 09:45.", text)
        self.assertIn("Next action: not permitted.", text)
        self.assertNotIn("Next action: permitted.", text)
        self.assertNotIn("too old", text)
        self.assertNotIn("maximum age", text)

    def test_a_pending_gate_is_named_with_its_link_and_time(self):
        self.checkpoint(
            "--claim-holder", "bea",
            "--claim-reader", "ada",
            "--claim-match", "false",
            "--claim-link", CLAIM,
            "--claim-as-of", "09:45",
            "--gate-name", "review of a41c0d2",
            "--gate-link", GATE,
            "--gate-as-of", "09:45")
        text = self.words()["checkpoint_words"]
        self.assertIn("gate pending: review of a41c0d2", text)
        self.assertIn(GATE, text)
        self.assertEqual(text.count("as of 09:45."), 2)
        self.assertIn("Next action: not permitted.", text)
        self.assertNotIn("hours", text)

    def test_a_clear_read_shows_the_next_action_permitted(self):
        self.checkpoint(
            "--evidence-check", "PR checks",
            "--evidence-result", "green",
            "--evidence-revision", CURRENT,
            "--claim-holder", "ada",
            "--claim-reader", "ada",
            "--claim-match", "true",
            "--claim-link", CLAIM,
            "--claim-as-of", "09:45",
            "--prereq-id", "HH-S-007",
            "--prereq-state", "done",
            "--prereq-link", PREREQ)
        text = self.words()["checkpoint_words"]
        self.assertIn("Baseline: green.", text)
        self.assertIn("Mark: current.", text)
        self.assertIn("Next action: permitted.", text)
        self.assertNotIn("not permitted", text)
        self.assertNotIn("claim mismatch", text)
        self.assertNotIn("gate pending", text)
        self.assertIn("as of 09:45.", text)

    def test_stale_evidence_is_not_permitted(self):
        self.checkpoint(
            "--evidence-check", "PR checks",
            "--evidence-result", "green",
            "--evidence-revision", STALE,
            "--claim-holder", "ada",
            "--claim-reader", "ada",
            "--claim-match", "true",
            "--claim-link", CLAIM,
            "--claim-as-of", "09:45",
            "--prereq-id", "HH-S-007",
            "--prereq-state", "done",
            "--prereq-link", PREREQ)
        text = self.words()["checkpoint_words"]
        self.assertIn("Mark: stale.", text)
        self.assertIn("Next action: not permitted.", text)

    def test_a_waiting_prerequisite_is_not_permitted(self):
        self.checkpoint(
            "--evidence-check", "PR checks",
            "--evidence-result", "green",
            "--evidence-revision", CURRENT,
            "--claim-holder", "ada",
            "--claim-reader", "ada",
            "--claim-match", "true",
            "--claim-link", CLAIM,
            "--claim-as-of", "09:45",
            "--prereq-id", "HH-S-007",
            "--prereq-state", "waiting",
            "--prereq-link", PREREQ)
        text = self.words()["checkpoint_words"]
        self.assertIn("Next action: not permitted.", text)
        self.assertNotIn("waiting on", text)

    def test_a_red_baseline_is_not_permitted(self):
        self.wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", CURRENT,
            "--baseline-revision", CURRENT,
            "--baseline-command", "pytest -q",
            "--baseline-result", "red",
            "--baseline-detail", "test_preaction",
            "--next-action", "read the gates",
            "--evidence-check", "PR checks",
            "--evidence-result", "green",
            "--evidence-revision", CURRENT,
            "--claim-holder", "ada",
            "--claim-reader", "ada",
            "--claim-match", "true",
            "--claim-link", CLAIM,
            "--claim-as-of", "09:45",
            "--prereq-id", "HH-S-007",
            "--prereq-state", "done",
            "--prereq-link", PREREQ)
        text = self.words()["checkpoint_words"]
        self.assertIn("Baseline: red.", text)
        self.assertIn("Next action: not permitted.", text)

    def test_an_unpaired_gate_writes_nothing(self):
        before = self.log_text()
        proc = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", CURRENT,
            "--baseline-revision", CURRENT,
            "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "read the gates",
            "--gate-name", "review of a41c0d2")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn(
            "name each gate, its link, and when it was brought back",
            proc.stderr)
        self.assertEqual(self.log_text(), before)

    def test_a_bare_claim_link_writes_nothing(self):
        before = self.log_text()
        proc = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", CURRENT,
            "--baseline-revision", CURRENT,
            "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "read the gates",
            "--claim-holder", "bea",
            "--claim-reader", "ada",
            "--claim-match", "false",
            "--claim-link", "PR #5",
            "--claim-as-of", "09:45")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("give the full link", proc.stderr)
        self.assertEqual(self.log_text(), before)

    def test_an_http_claim_link_writes_nothing(self):
        # #174: claim links must be https.
        before = self.log_text()
        proc = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", CURRENT,
            "--baseline-revision", CURRENT,
            "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "read the gates",
            "--claim-holder", "bea",
            "--claim-reader", "ada",
            "--claim-link", "http://example.com/issues/430",
            "--claim-as-of", "09:45")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("https://", proc.stderr)
        self.assertEqual(self.log_text(), before)

    def test_no_written_field_is_always_empty(self):
        # #173: evidence rows carry no link; a pending gate with no
        # revision carries no revision field.
        self.checkpoint(*self._clear(
            "--evidence-result", "green",
            "--gate-name", "review", "--gate-link", GATE,
            "--gate-as-of", "09:45"))
        rec = self.words()["checkpoint_history"][-1]
        self.assertNotIn("link", rec["evidence"][0])
        self.assertNotIn("revision", rec["gates"][0])

    def test_an_old_record_with_empty_fields_still_reads(self):
        # #173: records written before the fix carry "" and still read.
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        import checkpoint
        rec = {
            "recorded_at": "t", "recorded_by": "ada",
            "baseline": {"revision": CURRENT, "command": "pytest -q",
                         "result": "green"},
            "revision": {"url": URL, "sha": CURRENT},
            "next": {"type": "action", "text": "go", "link": "",
                     "cleared_by": ""},
            "evidence": [{"check": "PR checks", "result": "green",
                          "revision": CURRENT, "link": ""}],
            "gates": [{"name": "review", "revision": "", "link": GATE,
                       "as_of": "09:45"}],
            "claim": {"holder": "ada", "reader": "ada", "match": True,
                      "link": CLAIM, "as_of": "09:45"},
        }
        text = checkpoint.words({"checkpoint_history": [rec]})
        self.assertIn("Mark: current.", text)
        self.assertIn("gate pending: review (%s)." % GATE, text)
        self.assertIn("Next action: not permitted.", text)
        self.assertIn("PR checks green @ %s current" % CURRENT,
                      checkpoint.resume_here({"checkpoint_history": [rec]}))

    def test_a_passed_gate_is_listed_and_permits(self):
        # #176: a gate recorded as passed on the current revision is shown
        # and does not block the next action.
        self.checkpoint(*self._clear(
            "--evidence-result", "green",
            "--gate-name", "review", "--gate-link", GATE,
            "--gate-as-of", "09:45", "--gate-state", "passed",
            "--gate-revision", CURRENT))
        shown = self.words()
        gate = shown["checkpoint_history"][-1]["gates"][0]
        self.assertEqual(gate["state"], "passed")
        self.assertEqual(gate["revision"], CURRENT)
        text = shown["checkpoint_words"]
        self.assertIn("gate passed: review at %s (%s)." % (CURRENT[:8], GATE),
                      text)
        self.assertNotIn("gate pending", text)
        self.assertIn("Next action: permitted.", text)

    def test_a_pending_gate_beside_a_passed_one_is_not_permitted(self):
        # #176: a pending gate still blocks the next action.
        self.checkpoint(*self._clear(
            "--evidence-result", "green",
            "--gate-name", "review", "--gate-link", GATE,
            "--gate-as-of", "09:45", "--gate-state", "passed",
            "--gate-revision", CURRENT,
            "--gate-name", "security", "--gate-link", GATE,
            "--gate-as-of", "09:45", "--gate-state", "pending",
            "--gate-revision", ""))
        text = self.words()["checkpoint_words"]
        self.assertIn("gate passed: review", text)
        self.assertIn("gate pending: security", text)
        self.assertIn("Next action: not permitted.", text)

    def test_a_gate_passed_on_another_revision_is_not_permitted(self):
        self.checkpoint(*self._clear(
            "--evidence-result", "green",
            "--gate-name", "review", "--gate-link", GATE,
            "--gate-as-of", "09:45", "--gate-state", "passed",
            "--gate-revision", STALE))
        text = self.words()["checkpoint_words"]
        self.assertIn("gate passed: review at %s; %s not checked"
                      % (STALE[:8], CURRENT[:8]), text)
        self.assertIn("Next action: not permitted.", text)

    def test_bad_gate_states_write_nothing(self):
        before = self.log_text()
        cases = [
            (("--gate-state", "passed"),
             "a passed gate names the full revision"),
            (("--gate-state", "passed", "--gate-revision", "a41c0d2"),
             "give the full revision"),
            (("--gate-state", "pending", "--gate-state", "passed"),
             "name each gate's state and revision"),
        ]
        for extra, words in cases:
            proc = self.run_wl(
                "checkpoint", self.item,
                "--url", URL, "--sha", CURRENT,
                "--baseline-revision", CURRENT,
                "--baseline-command", "pytest -q",
                "--baseline-result", "green",
                "--next-action", "read the gates",
                "--gate-name", "review", "--gate-link", GATE,
                "--gate-as-of", "09:45", *extra)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn(words, proc.stderr)
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        import checkpoint
        import checkpoint_model
        with self.assertRaises(checkpoint.Refused) as refused:
            checkpoint_model._gate_rows((["g"], [GATE], ["09:45"], ["done"], None))
        self.assertIn("pending or passed", refused.exception.args[0])
        self.assertEqual(checkpoint_model._gate_rows(([], [], [], [], [])), [])
        self.assertEqual(self.log_text(), before)

    def test_a_checkpoint_without_a_claim_or_gate_keeps_its_sentence(self):
        self.checkpoint()
        text = self.words()["checkpoint_words"]
        self.assertIn("Next action: read the gates.", text)
        self.assertNotIn("not permitted", text)
        self.assertNotIn("claim mismatch", text)
        self.assertNotIn("as of", text)

    def _clear(self, *extra):
        return (
            "--evidence-check", "PR checks",
            "--evidence-revision", CURRENT,
            "--claim-holder", "ada",
            "--claim-reader", "ada",
            "--claim-link", CLAIM,
            "--claim-as-of", "09:45") + extra

    def test_failing_evidence_at_the_current_revision_is_not_permitted(self):
        # #145: a current row that did not pass blocks the next action.
        self.checkpoint(*self._clear("--evidence-result", "fail"))
        text = self.words()["checkpoint_words"]
        self.assertIn("Mark: current.", text)
        self.assertIn("Next action: not permitted.", text)
        proc = self.run_wl("show", self.item, "--require-permitted")
        self.assertEqual(proc.returncode, 2, proc.stderr)

    def test_require_permitted_exits_zero_on_a_clear_read(self):
        self.checkpoint(*self._clear("--evidence-result", "green"))
        proc = self.run_wl("show", self.item, "--require-permitted")
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_the_claim_match_follows_from_the_identities(self):
        # #149: an omitted match is computed, a contradicting one refused.
        self.checkpoint(*self._clear("--evidence-result", "green"))
        claim = self.words()["checkpoint_history"][-1]["claim"]
        self.assertIs(claim["match"], True)
        before = self.log_text()
        proc = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", CURRENT,
            "--baseline-revision", CURRENT,
            "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "read the gates",
            "--claim-holder", "bea", "--claim-reader", "ada",
            "--claim-match", "true",
            "--claim-link", CLAIM, "--claim-as-of", "09:45")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("does not agree with the identities", proc.stderr)
        self.assertEqual(self.log_text(), before)

    def test_a_claim_read_for_someone_else_is_refused(self):
        before = self.log_text()
        proc = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", CURRENT,
            "--baseline-revision", CURRENT,
            "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "read the gates",
            "--claim-holder", "bea", "--claim-reader", "bea",
            "--claim-link", CLAIM, "--claim-as-of", "09:45")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("the claim reader is you: ada", proc.stderr)
        self.assertEqual(self.log_text(), before)

    def test_an_unfinished_dependency_gives_one_verdict(self):
        # #152: depends_on and the pre-action facts give a single verdict.
        dep = self.wl("add", "Finish the prerequisite")
        self.wl("update", self.item, "--add-depends-on", dep)
        self.checkpoint(*self._clear("--evidence-result", "green"))
        text = self.words()["checkpoint_words"]
        self.assertIn("waiting on: Finish the prerequisite.", text)
        self.assertEqual(text.count("Next action: "), 2)  # the action + one verdict
        self.assertIn("Next action: not permitted.", text)
        self.assertNotIn("Next action: permitted.", text)
        self.wl("close", dep)
        text = self.words()["checkpoint_words"]
        self.assertIn("Next action: permitted.", text)
        self.assertNotIn("dependency-ready", text)

    def test_keep_next_by_someone_else_is_refused(self):
        # #147: the tracker correction needs the claim.
        self.checkpoint(*self._clear("--evidence-result", "green"))
        before = self.log_text()
        proc = subprocess.run(
            [sys.executable, self.wl_path, "--actor", "bea", "keep-next",
             self.item, "--text", "do something else",
             "--edited-by", "bea"],
            cwd=self.dir, capture_output=True, text=True,
            env=dict(os.environ, WORKLOG_NO_SESSION_WARN="1"))
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("claim held by ada", proc.stderr)
        self.assertEqual(self.log_text(), before)

    def test_keep_next_names_the_editor(self):
        self.checkpoint(*self._clear("--evidence-result", "green"))
        proc = self.run_wl("keep-next", self.item, "--text", "rerun")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("name who edited the tracker text", proc.stderr)
        self.wl("keep-next", self.item, "--text", "rerun",
                "--edited-by", "Rick")
        nxt = self.words()["checkpoint_history"][-1]["next"]
        self.assertEqual(nxt["text"], "rerun")
        self.assertEqual(nxt["edited_by"], "Rick")
        self.assertEqual(nxt["edited_via"], "tracker")


if __name__ == "__main__":
    unittest.main()
