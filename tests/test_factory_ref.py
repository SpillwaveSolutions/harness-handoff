#!/usr/bin/env python3
"""#156. Record what a workflow import resolved to, and the gates that applied.

The blueprint A/B fixture: the consuming workflow's revision and stage stay
fixed while the same import resolves to blueprint A on the recorded run and
to blueprint B on resume. The checkpoint still names the next step, and the
evidence recorded for A is shown as not covering B. No workflow runtime is
involved (OUT-003): the reader names what the import resolves to now.
Sample names follow C-003 (Northstar, Lumenfield).
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_preaction  # noqa: E402
from test_preaction import CURRENT, CLAIM  # noqa: E402

FACTORY_REV = "b7e1c0de" + ("2" * 32)
A = "lumenfield-review@1.4.2"
B = "lumenfield-review@1.5.0"


class FactoryRef(unittest.TestCase):
    # Borrow the sandbox, not PreactionRead's tests.
    setUp = test_preaction.PreactionRead.setUp
    run_wl = test_preaction.PreactionRead.run_wl
    wl = test_preaction.PreactionRead.wl
    log_text = test_preaction.PreactionRead.log_text
    checkpoint = test_preaction.PreactionRead.checkpoint
    def recorded(self, *extra):
        self.checkpoint(
            "--evidence-check", "blueprint review",
            "--evidence-result", "green",
            "--evidence-revision", CURRENT,
            "--claim-holder", "ada", "--claim-reader", "ada",
            "--claim-match", "true", "--claim-link", CLAIM,
            "--claim-as-of", "09:45",
            "--factory-spec", "northstar/release.factory.yml",
            "--factory-revision", FACTORY_REV,
            "--factory-stage", "review",
            "--factory-import", "review-blueprint=" + A,
            "--factory-gate", "security-review",
            "--factory-gate", "sponsor-approval",
            *extra)

    def show(self, *extra):
        p = self.run_wl("show", self.item, *extra)
        return p, (json.loads(p.stdout) if p.stdout.strip() else None)

    def test_the_reference_records_the_import_and_the_applied_gates(self):
        self.recorded()
        _, item = self.show()
        ref = item["checkpoint_history"][-1]["factory_ref"]
        self.assertEqual(ref, {
            "spec": "northstar/release.factory.yml",
            "revision": FACTORY_REV, "stage": "review",
            "imports": [{"name": "review-blueprint", "resolved": A}],
            "gates_applied": ["security-review", "sponsor-approval"]})
        text = item["checkpoint_words"]
        self.assertIn("Workflow: northstar/release.factory.yml at b7e1c0de, "
                      "stage review.", text)
        self.assertIn("Import review-blueprint resolved to %s when recorded."
                      % A, text)
        self.assertIn("Gates applied: security-review, sponsor-approval.", text)

    def test_the_same_resolution_on_resume_stays_permitted(self):
        self.recorded()
        p, item = self.show("--factory-import", "review-blueprint=" + A,
                            "--require-permitted")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("Next action: permitted.", item["checkpoint_words"])
        self.assertNotIn("do not cover", item["checkpoint_words"])

    def test_blueprint_b_on_resume_is_not_covered_by_evidence_for_a(self):
        self.recorded()
        p, item = self.show("--factory-import", "review-blueprint=" + B,
                            "--require-permitted")
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        text = item["checkpoint_words"]
        self.assertIn("Next action: read the gates.", text)
        self.assertIn("Import review-blueprint now resolves to %s, not %s: "
                      "evidence and verdicts recorded for %s do not cover %s."
                      % (B, A, A, B), text)
        self.assertIn("Next action: not permitted.", text)
        # The factory commit and stage did not move; the log did not change.
        ref = item["checkpoint_history"][-1]["factory_ref"]
        self.assertEqual(ref["revision"], FACTORY_REV)
        self.assertEqual(ref["stage"], "review")

    def test_without_a_resume_resolution_the_read_is_unchanged(self):
        self.recorded()
        p, item = self.show("--require-permitted")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_an_import_the_checkpoint_never_recorded_is_not_covered(self):
        self.checkpoint(
            "--evidence-check", "PR checks", "--evidence-result", "green",
            "--evidence-revision", CURRENT,
            "--claim-holder", "ada", "--claim-reader", "ada",
            "--claim-match", "true", "--claim-link", CLAIM,
            "--claim-as-of", "09:45")
        p, item = self.show("--factory-import", "review-blueprint=" + B)
        self.assertIn("was not recorded on this checkpoint", item["checkpoint_words"])
        self.assertIn("Next action: not permitted.", item["checkpoint_words"])

    def test_a_checkpoint_without_imports_is_unchanged(self):
        self.checkpoint()
        _, item = self.show()
        rec = item["checkpoint_history"][-1]
        self.assertNotIn("factory_ref", rec)
        self.assertNotIn("Workflow:", item["checkpoint_words"])

    def test_a_reference_without_imports_or_gates_is_allowed(self):
        self.checkpoint("--factory-spec", "northstar/release.factory.yml",
                        "--factory-stage", "build")
        _, item = self.show()
        ref = item["checkpoint_history"][-1]["factory_ref"]
        self.assertEqual(ref, {"spec": "northstar/release.factory.yml",
                               "revision": "", "stage": "build"})
        self.assertIn("Workflow: northstar/release.factory.yml, stage build.",
                      item["checkpoint_words"])

    def test_refusals_store_nothing(self):
        before = self.log_text()
        for extra in (("--factory-import", "review-blueprint"),
                      ("--factory-import", "=" + A),
                      ("--factory-spec", "northstar/release.factory.yml"),
                      ("--factory-stage", "review")):
            p = self.run_wl(
                "checkpoint", self.item, "--url",
                "https://github.com/SpillwaveSolutions/harness-handoff/commit/"
                + CURRENT, "--sha", CURRENT, "--baseline-revision", CURRENT,
                "--baseline-command", "pytest -q", "--baseline-result", "green",
                "--next-action", "x", *extra)
            self.assertNotEqual(p.returncode, 0, extra)
        self.assertEqual(self.log_text(), before)
        p = self.run_wl("show", self.item, "--factory-import", "bad")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("NAME=RESOLVED", p.stderr)

    def test_a_secret_in_the_reference_is_refused(self):
        p = self.run_wl(
            "checkpoint", self.item, "--url",
            "https://github.com/SpillwaveSolutions/harness-handoff/commit/"
            + CURRENT, "--sha", CURRENT, "--baseline-revision", CURRENT,
            "--baseline-command", "pytest -q", "--baseline-result", "green",
            "--next-action", "x", "--factory-spec", "s", "--factory-stage",
            "review", "--factory-import",
            "bp=ghp_" + "A" * 36)
        self.assertIn("remove the secret", p.stderr + p.stdout)


if __name__ == "__main__":
    unittest.main()
