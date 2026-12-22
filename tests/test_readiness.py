#!/usr/bin/env python3
"""HH-S-019, HH-S-020 and HH-S-028 (#22, #23, #31, #75 to #78, #93, #94).

`worklog review` shows a reviewer the evidence for the revision under
review. `worklog readiness` shows the sponsor every subtask before a
parent's close, and `worklog close` refuses a parent that is not ready.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import readiness  # noqa: E402
import sync_dispatch  # noqa: E402
import test_dispatch as _td  # noqa: E402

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

    def checkpoint(self, item, sha=NEW, evidence=None, verdict=None,
                   claim=None, actor=None, check="pytest", kind="verdict"):
        """evidence: (revision, result). verdict: (revision, result, by)."""
        args = ["checkpoint", item, "--url", URL + sha, "--sha", sha,
                "--baseline-revision", sha, "--baseline-command", "pytest",
                "--baseline-result", "green", "--next-action", "ask for review",
                "--override-gate", "test fixture"]
        if evidence:
            args += ["--evidence-check", check, "--evidence-revision",
                     evidence[0], "--evidence-result", evidence[1]]
        if verdict:
            args += ["--verdict-kind", kind, "--verdict-revision",
                     verdict[0], "--verdict-result", verdict[1],
                     "--verdict-by", verdict[2]]
        if claim:
            args += ["--claim-holder", claim, "--claim-reader", actor or claim,
                     "--claim-link", "https://example.com/claims/1",
                     "--claim-as-of", "2026-12-22T10:00:00Z"]
        self.wl(*args, actor=actor or claim or "ada")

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
        self.assertIn("No checkpoint, check, or verdict names this revision.", out)
        self.assertIn("The latest checkpoint is at another revision: " + OLD, out)
        self.assertIn("Verdict: no verdict", out)

    def test_current_evidence_and_the_default_revision(self):
        self.checkpoint(self.item, evidence=(NEW, "pass"),
                        verdict=(NEW, "approved", "bea"))
        out = self.review()
        self.assertIn("(the latest checkpoint's)", out)
        self.assertIn("pytest: pass at a41c0d20, current", out)
        self.assertNotIn("no evidence", out)
        self.assertNotIn("names this revision", out)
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
        for bad in ("a41c", "not-a-sha", ""):
            p = self.run_wl("review", self.item, "--revision", bad)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("7 or more characters", p.stderr)
        # The other revision is an earlier checkpoint's, with no evidence
        # and no verdict.
        self.checkpoint(self.item, sha="a41c0d20" + "2" * 32)
        p = self.run_wl("review", self.item, "--revision", "a41c0d2")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("more than one revision", p.stderr)

    def test_a_failed_check_on_the_revision_is_failing(self):
        self.checkpoint(self.item, evidence=(NEW, "fail"))
        out = self.review("--revision", NEW)
        self.assertIn("pytest: fail at a41c0d20, failing", out)
        self.assertNotIn("current", out)

    def test_an_independent_verdict_is_not_hidden_by_the_holders_own(self):
        self.checkpoint(self.item, claim="ada", verdict=(NEW, "pass", "bea"))
        self.checkpoint(self.item, claim="ada", verdict=(NEW, "pass", "ada"))
        out = self.review()
        self.assertIn("Verdict: pass by bea at a41c0d20; recorded by ada, "
                      "who held the work", out)
        self.assertNotIn("not a review", out)

    def test_an_owner_without_a_claim_hands_the_item_on(self):
        self.wl("update", self.item, "--owner", "ada")
        self.checkpoint(self.item)
        self.wl("update", self.item, "--owner", "bea")
        self.checkpoint(self.item, sha=OLD, actor="bea",
                        verdict=(NEW, "pass", "ada"))
        self.assertIn("the reviewer held the work",
                      self.review("--revision", NEW))

    def test_a_verdict_in_the_checkpoint_that_hands_the_item_on(self):
        self.wl("update", self.item, "--owner", "ada")
        self.checkpoint(self.item, claim="bea", actor="ada",
                        verdict=(NEW, "pass", "ada"))
        self.assertIn("the reviewer held the work", self.review())

    def test_a_reviewer_who_takes_over_in_the_same_checkpoint(self):
        """bea did not hold the work when she reviewed it."""
        self.wl("update", self.item, "--owner", "ada")
        self.checkpoint(self.item, claim="bea", actor="ada",
                        verdict=(NEW, "pass", "bea"))
        out = self.review()
        self.assertIn("recorded by ada, who held the work", out)
        self.assertNotIn("not a review", out)
        self.assertIn("1 subtask, 1 verdict recorded by the holder for the "
                      "reviewer", self.wl("readiness", self.parent))

    def test_the_holders_later_disagreement_is_shown(self):
        self.checkpoint(self.item, claim="ada", verdict=(NEW, "pass", "bea"))
        self.checkpoint(self.item, claim="ada", verdict=(NEW, "fail", "ada"))
        self.assertIn("Verdict: pass by bea at a41c0d20; recorded by ada, who "
                      "held the work; ada, who held the work, later recorded "
                      "fail", self.review())

    def test_a_holders_verdict_on_another_revision_overrules_nothing(self):
        self.checkpoint(self.item, sha=OLD, claim="ada",
                        verdict=(OLD, "pass", "bea"))
        self.checkpoint(self.item, sha=OLD, claim="ada",
                        verdict=("c" * 40, "fail", "ada"))
        self.checkpoint(self.item, claim="ada")
        self.assertNotIn("later recorded", self.review())

    def test_an_old_checkpoint_that_hands_the_item_to_the_reviewer(self):
        row = {"kind": "verdict", "by": "bea", "result": "pass",
               "revision": NEW, "recorded_by": "ada"}
        item = {"id": "X", "owner": "bea", "checkpoint_history": [
            {"revision": {"sha": NEW}, "recorded_by": "ada",
             "claim": {"holder": "bea"}, "verdicts": [row]}]}
        facts = readiness.assess(item)
        self.assertFalse(facts["own_work"])
        self.assertEqual(readiness.verdict_phrase(facts), "pass by bea at "
                         "a41c0d20; recorded by ada, who held the work "
                         "(inferred from an older checkpoint)")
        # ada's own later disagreement, also from an old checkpoint.
        item["checkpoint_history"].append(
            {"revision": {"sha": NEW}, "recorded_by": "ada",
             "verdicts": [dict(row, by="ada", result="fail")]})
        self.assertIn("ada, who held the work (inferred from an older "
                      "checkpoint), later recorded fail",
                      readiness.verdict_phrase(readiness.assess(item)))

    def test_evidence_is_partial_while_a_check_is_stale(self):
        def rec(sha, check):
            return {"revision": {"sha": sha}, "evidence": [
                {"check": check, "result": "pass", "revision": sha}]}
        item = {"id": "X", "checkpoint_history": [rec(OLD, "lint"),
                                                  rec(NEW, "pytest")]}
        self.assertEqual(readiness.assess(item)["evidence"], "partial")
        item["checkpoint_history"].append(rec(NEW, "lint"))
        self.assertEqual(readiness.assess(item)["evidence"], "current")

    def test_forty_characters_can_start_a_longer_id(self):
        long = NEW + "3" * 24
        self.checkpoint(self.item, sha=long, evidence=(long, "pass"))
        self.assertIn("Revision under review: " + long,
                      self.review("--revision", NEW))

    def test_a_verdict_on_an_item_nobody_held_says_so(self):
        self.checkpoint(self.item, verdict=(NEW, "pass", "ada"))
        self.wl("update", self.item, "--owner", "cam")
        out = self.review()
        self.assertTrue(out.endswith("Verdict: pass by ada at a41c0d20; nobody is "
                                     "recorded as holding the work"), out)

    def test_a_guessed_holder_is_named_for_an_independent_verdict_too(self):
        item = {"id": "X", "owner": "cam", "checkpoint_history": [
            {"revision": {"sha": NEW}, "recorded_by": "ada", "verdicts": [
                {"kind": "verdict", "by": "ada", "result": "pass",
                 "revision": NEW, "recorded_by": "ada"}]}]}
        self.assertEqual(readiness.verdict_phrase(readiness.assess(item)),
                         "pass by ada at a41c0d20; the holder is inferred "
                         "from an older checkpoint")

    def test_the_most_recently_judged_revision_comes_first(self):
        """Neither covers the current one: bea's is older than ada's."""
        self.checkpoint(self.item, sha=OLD, claim="ada",
                        verdict=(OLD, "pass", "bea"))
        self.checkpoint(self.item, sha="c" * 40, claim="ada",
                        verdict=("c" * 40, "fail", "ada"))
        self.checkpoint(self.item, claim="ada")
        self.assertIn("Verdict: fail by ada at cccccccc", self.review())

    def test_an_approval_is_not_a_verdict(self):
        self.checkpoint(self.item, verdict=(NEW, "approved", "rick"),
                        kind="approval")
        self.assertIn("Verdict: no verdict", self.review())

    def test_a_name_longer_than_a_commit_id_is_refused(self):
        self.checkpoint(self.item)
        for bad in (NEW + "1", "a" * 65):
            p = self.run_wl("review", self.item, "--revision", bad)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("not a full commit id", p.stderr)

    def test_two_revisions_never_share_a_short_name(self):
        twin = "a41c0d20" + "2" * 32
        self.checkpoint(self.item, evidence=(twin, "pass"),
                        verdict=(twin, "pass", "bea"))
        out = self.review()
        self.assertIn("no evidence for a41c0d201111", out)
        self.assertIn("pytest: pass at a41c0d202222, stale", out)
        self.assertIn("at a41c0d202222; a41c0d201111 not reviewed", out)

    def test_which_verdict_is_shown(self):
        def item(*rows):
            return {"id": "X", "checkpoint_history": [
                {"revision": {"sha": NEW}, "held_by": "ada", "verdicts": [
                    {"kind": "verdict", "by": by, "result": "pass",
                     "revision": sha} for by, sha in rows]}]}

        def said(*rows):
            return readiness.verdict_phrase(readiness.assess(item(*rows)))
        self.assertEqual(said(("bea", "")), "pass by bea at an unknown "
                         "revision; a41c0d20 not reviewed")
        # The holder's own verdict covers this revision; bea's does not, so
        # it cannot stand in for a review of it.
        self.assertEqual(said(("bea", OLD), ("ada", NEW)), "pass by ada at "
                         "a41c0d20; the reviewer held the work, so it is not "
                         "a review")
        self.assertEqual(said(), "no verdict")

    def test_own_work_stays_own_work_after_a_handoff(self):
        """The holder when the verdict was given counts, not today's."""
        self.wl("update", self.item, "--owner", "ada")
        self.checkpoint(self.item, verdict=(NEW, "pass", "ada"))
        self.wl("update", self.item, "--owner", "cam")
        self.assertIn("the reviewer held the work", self.review())
        self.checkpoint(self.item, claim="cam")
        self.assertIn("the reviewer held the work", self.review())

    def test_a_reviewer_who_takes_the_item_later_did_review_it(self):
        self.checkpoint(self.item, claim="ada", verdict=(NEW, "pass", "bea"))
        self.checkpoint(self.item, claim="bea", actor="ada")
        self.checkpoint(self.item, claim="bea")
        self.assertNotIn("not a review", self.review())

    def test_handing_the_item_on_does_not_make_its_worker_a_reviewer(self):
        self.checkpoint(self.item, sha=OLD, claim="ada")
        self.checkpoint(self.item, claim="bea", actor="ada")
        self.checkpoint(self.item, claim="bea", verdict=(NEW, "pass", "ada"))
        self.assertIn("the reviewer held the work", self.review())

    def test_a_verdict_without_a_recorded_holder_uses_the_last_claim(self):
        """A log from before the checkpoint named its holder."""
        row = {"kind": "verdict", "by": "Ada", "result": "pass", "revision": NEW}
        first = {"revision": {"sha": OLD}, "claim": {"holder": "ada"}}
        second = {"revision": {"sha": NEW}, "verdicts": [row]}
        item = {"id": "X", "owner": "bea", "checkpoint_history": [first, second]}
        self.assertTrue(readiness.assess(item)["own_work"])
        item["checkpoint_history"] = [second]
        self.assertFalse(readiness.assess(item)["own_work"])
        item["owner"] = "ada"
        facts = readiness.assess(item)
        self.assertTrue(facts["own_work"])
        self.assertIn("held the work (inferred from an older checkpoint)",
                      readiness.verdict_phrase(facts))

    def test_no_checkpoint(self):
        self.assertIn("nothing to review yet", self.review())


class Readiness(Workspace):
    def test_every_subtask_shows_state_verdict_and_evidence(self):
        good = self.finished("Good")
        stale = self.finished("Stale", evidence=(OLD, "pass"),
                              verdict=(OLD, "pass", "bea"))
        red = self.finished("Red", evidence=(NEW, "fail"))
        mixed = self.child("Mixed")
        self.checkpoint(mixed, sha=OLD, evidence=(OLD, "pass"), check="lint")
        self.checkpoint(mixed, evidence=(NEW, "pass"))
        open_ = self.child("Open")
        self.wl("update", open_, "--status", "in_progress")
        before = self.log()
        out = self.wl("readiness", self.parent)
        self.assertEqual(self.log(), before)
        self.assertIn("5 subtasks", out)
        parts = {i: out.split(i)[1].split("\n  0")[0]
                 for i in (good, stale, red, mixed, open_)}
        self.assertIn("State: done", parts[good])
        self.assertIn("Verdict: pass by bea at a41c0d20", parts[good])
        self.assertIn("Evidence: current at a41c0d20", parts[good])
        self.assertIn("8996527e; a41c0d20 not reviewed", parts[stale])
        self.assertIn("Evidence: stale: pytest at 8996527e, not a41c0d20", parts[stale])
        self.assertIn("Evidence: failing at a41c0d20", parts[red])
        self.assertIn("Evidence: partial at a41c0d20; lint at 8996527e, stale",
                      parts[mixed])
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
        self.assertRegex(out, r"Dropped\n    State: cancelled\n"
                              r"    Verdict: not needed \(cancelled\)\nClose:")

    def test_the_holder_cannot_review_their_own_work(self):
        item = self.wl("add", "Own work", "--parent", self.parent, "--owner", "Ada")
        self.checkpoint_as_holder(item)
        self.assertIn("the reviewer held the work", self.wl("readiness", self.parent))

    def checkpoint_as_holder(self, item):
        self.wl("update", item, "--owner", "ada")
        self.checkpoint(item, verdict=(NEW, "pass", "Ada"))

    def test_a_parent_cycle_terminates(self):
        items = {"R": {"id": "R", "parent": "C"}, "C": {"id": "C", "parent": "R"}}
        self.assertEqual([(i["id"], k) for _d, i, k
                          in readiness.subtasks(items, "R")], [("C", False)])


class Close(Workspace):
    """HH-S-028 (FR-028): #31, #93, #94."""

    def sponsors(self, line="[RichardHightower, rick]"):
        with open(os.path.join(self.dir, ".work", "config.yml"), "w",
                  encoding="utf-8") as fh:
            fh.write("handoff:\n  sponsors: %s\n" % line)

    def refused(self, *args, actor="ada"):
        before = self.log()
        p = self.run_wl("close", self.parent, *args, actor=actor)
        self.assertNotEqual(p.returncode, 0, p.stdout)
        self.assertEqual(self.log(), before, "a refused close writes nothing")
        return p.stderr

    def shown(self):
        return json.loads(self.wl("show", self.parent))

    def test_an_open_subtask_is_named(self):
        self.sponsors()
        self.finished("Good")
        open_ = self.child("Still going")
        self.wl("update", open_, "--status", "in_progress")
        err = self.refused("--approve", actor="rick")
        self.assertIn(open_, err)
        self.assertIn("in_progress", err)
        # `close` stops at the older open-children guard; this is the text
        # of the check under test.
        self.assertIn("  %s  Still going: open (in progress)" % open_,
                      self.wl("readiness", self.parent))

    def test_a_stale_subtask_is_named_beside_an_open_one(self):
        self.child("Still going")
        stale = self.finished("Stale", verdict=(OLD, "pass", "bea"))
        err = self.refused()
        self.assertIn("1 open child item:", err)
        self.assertIn("Finished, but not ready:\n  %s  Stale: stale, pass by "
                      "bea" % stale, err)
        self.assertEqual(err.count("Still going"), 1)

    def test_another_word_does_not_accept(self):
        self.finished("Good", verdict=(NEW, "LGTM", "bea"))
        self.assertIn("not accepted, LGTM by bea", self.refused())

    def test_a_status_write_that_reopens_drops_the_record(self):
        self.sponsors()
        self.finished("Good")
        for how in ("resolve", "ingest"):
            with self.subTest(how=how):
                self.wl("close", self.parent, "--approve", actor="rick")
                self.assertIn("close_approval", self.shown())
                if how == "resolve":
                    self.wl("conflict", self.parent, "--field", "status",
                            "--local", "done", "--remote", "todo",
                            "--remote-rev", "r1")
                    self.wl("resolve", self.parent, "--field", "status",
                            "--take", "remote")
                else:
                    self.wl("ingest", self.parent, "--system", "github",
                            "--key", "7", "--rev", "r2", "--rev-ts-ms",
                            "1900000000000", "--set", "status=todo")
                got = self.shown()
                self.assertEqual(got["status"], "todo")
                self.assertNotIn("close_approval", got)

    def test_compaction_keeps_the_record(self):
        self.sponsors()
        self.finished("Good")
        for args, field in ((("--approve",), "close_approval"),
                            (("--force",), "close_forced")):
            if field == "close_forced":
                self.wl("reopen", self.parent)
                self.child("Bare")
            self.wl("close", self.parent, *args, actor="rick")
            record = self.shown()[field]
            self.wl("compact", "--yes")
            self.assertEqual(self.shown()[field], record)
            self.assertNotIn("passed over", self.wl("readiness", self.parent))

    def test_naming_a_sponsor_later_changes_no_subtask(self):
        self.child("Bare")
        self.wl("close", self.parent, "--force", actor="rick")
        self.sponsors()
        self.assertNotIn("passed over", self.wl("readiness", self.parent))

    def test_a_verdict_on_an_older_revision_is_stale(self):
        for configured in (False, True):
            with self.subTest(sponsors=configured):
                item = self.finished("Stale", verdict=(OLD, "pass", "bea"))
                if configured:
                    self.sponsors()
                err = self.refused(actor="rick")
                self.assertIn(item + "  Stale: stale, pass by bea at 8996527e; "
                              "a41c0d20 not reviewed", err)
                self.assertIn("Close: refused", self.wl("readiness", self.parent))

    def test_stale_or_failing_evidence_and_a_rejection_refuse(self):
        self.finished("Old run", evidence=(OLD, "pass"))
        self.finished("Red", evidence=(NEW, "fail"))
        self.finished("Rejected", verdict=(NEW, "revise", "bea"))
        err = self.refused()
        self.assertIn("Old run: evidence stale", err)
        self.assertIn("Red: evidence failing at a41c0d20", err)
        self.assertIn("Rejected: not accepted, revise by bea", err)

    def test_the_sponsor_approves_and_the_name_and_date_are_recorded(self):
        self.sponsors()
        item = self.finished("Good")
        self.assertIn("Close: ready, waits for the sponsor's approval",
                      self.wl("readiness", self.parent))
        self.assertIn("waits for the sponsor's approval", self.refused())
        # The sponsor's name alone is not the approval: the actor may be $USER.
        self.assertIn("--approve", self.refused(actor="rick"))
        self.assertIn("only the sponsor approves", self.refused("--approve"))
        self.wl("close", self.parent, "--approve", actor="rick")
        got = self.shown()
        self.assertEqual(got["status"], "done")
        ok = got["close_approval"]
        self.assertEqual(ok["by"], "rick")
        self.assertRegex(ok["at"], r"^\d{4}-\d\d-\d\dT")
        self.assertEqual(ok["subtasks"], [
            {"id": item, "revision": NEW, "verdict_by": "bea"}])
        self.assertIn("approved by the sponsor rick at " + ok["at"],
                      self.wl("readiness", self.parent))
        self.wl("reopen", self.parent)
        self.assertNotIn("close_approval", self.shown())

    def test_missing_facts_refuse_only_where_a_sponsor_is_named(self):
        bare = self.child("Bare")
        self.wl("close", bare)
        self.assertIn("Close: ready", self.wl("readiness", self.parent))
        self.sponsors()
        err = self.refused("--approve", actor="rick")
        self.assertIn("Bare: no verdict", err)
        self.assertIn("Bare: evidence none", err)
        self.sponsors("[]")
        self.wl("close", self.parent)
        self.assertNotIn("close_approval", self.shown())

    def test_the_holders_own_verdict_does_not_count(self):
        self.sponsors()
        item = self.child("Mine")
        self.wl("update", item, "--owner", "ada")
        self.checkpoint(item, evidence=(NEW, "pass"), verdict=(NEW, "pass", "Ada"))
        self.wl("close", item)
        self.assertIn("the reviewer held the work",
                      self.refused("--approve", actor="rick"))

    def test_force_is_the_sponsors_and_is_recorded(self):
        self.sponsors()
        bare = self.child("Bare")
        self.assertIn("only the sponsor may force", self.refused("--force"))
        self.wl("close", self.parent, "--force", actor="rick")
        forced = self.shown()["close_forced"]
        self.assertEqual(forced["by"], "rick")
        self.assertEqual(forced["over"], ["no sponsor's approval",
                                          bare + "  Bare: open (todo)"])
        self.wl("reopen", self.parent)
        self.wl("close", self.parent, "--force", "--approve", actor="rick")
        self.assertEqual(self.shown()["close_forced"]["over"],
                         [bare + "  Bare: open (todo)"])

    def test_force_on_a_ready_parent(self):
        self.sponsors()
        self.finished("Good")
        self.assertIn("nothing to force; approve it with --approve",
                      self.refused("--force", actor="rick"))
        self.wl("close", self.parent, "--force", "--approve", actor="rick")
        self.assertEqual(self.shown()["close_approval"]["by"], "rick")
        self.assertNotIn("close_forced", self.shown())

    def test_force_without_sponsors_records_only_what_it_passed_over(self):
        bare = self.child("Bare")
        self.wl("close", self.parent, "--force")
        self.assertEqual(self.shown()["close_forced"]["over"],
                         [bare + "  Bare: open (todo)"])
        self.wl("reopen", self.parent)
        self.wl("close", bare)
        self.wl("close", self.parent, "--force")
        self.assertNotIn("close_forced", self.shown())

    def test_the_tracker_flag_is_not_a_way_around_the_sponsor(self):
        self.sponsors()
        self.finished("Good")
        self.wl("link", self.parent, "--system", "github", "--key", "7")
        state = os.path.join(self.dir, ".work", "sync-state.json")
        # Nothing recorded, then what a sync that was killed leaves behind.
        for left in (None, {"pid": 1, "items": [self.parent]}):
            if left:
                with open(state, "w", encoding="utf-8") as fh:
                    json.dump({"closed_in_tracker": left}, fh)
            for extra in ((), ("--force",)):
                err = self.refused("--from-tracker", *extra)
                self.assertIn("--from-tracker is for `worklog sync`", err)

    def test_ingest_cannot_close_a_parent(self):
        item = self.finished("Good")
        args = ("--system", "github", "--key", "7", "--rev", "r1",
                "--rev-ts-ms", "1900000000000", "--set", "status=done")
        before = self.log()
        p = self.run_wl("ingest", self.parent, *args)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("only `worklog close` sets a parent done; it stays todo",
                      p.stderr)
        self.assertEqual(self.log(), before)
        self.wl("ingest", self.parent, *args, "--set", "title=Renamed")
        got = self.shown()
        self.assertEqual((got["status"], got["title"]), ("todo", "Renamed"))
        self.wl("ingest", item, *args)

    def test_a_later_close_replaces_the_record_of_an_earlier_one(self):
        self.sponsors()
        item = self.finished("Good")
        self.wl("close", self.parent, "--approve", actor="rick")
        self.checkpoint(item, evidence=(NEW, "fail"))
        self.wl("close", self.parent, "--force", actor="rick")
        got = self.shown()
        self.assertNotIn("close_approval", got)
        self.assertEqual(got["close_forced"]["by"], "rick")
        self.assertIn("forced by rick", self.wl("readiness", self.parent))

    def test_an_approval_covers_only_the_revisions_it_names(self):
        self.sponsors()
        item = self.finished("Good")
        self.wl("close", self.parent, "--approve", actor="rick")
        self.assertNotIn("passed over", self.wl("readiness", self.parent))
        self.checkpoint(item, sha=OLD, evidence=(OLD, "pass"),
                        verdict=(OLD, "pass", "bea"))
        self.assertIn("passed over: the subtasks changed after the close", self.wl("readiness", self.parent))

    def folded(self):
        return {i["id"]: i for i in json.loads(self.wl("fold"))}

    def test_a_subtask_reopened_or_added_after_the_approval_is_named(self):
        self.sponsors()
        item = self.finished("Good")
        self.wl("close", self.parent, "--approve", actor="rick")
        self.wl("reopen", item)
        out = self.wl("readiness", self.parent)
        self.assertEqual(out.count("passed over: "), 2)
        self.assertIn("passed over: %s  Good: open (todo)" % item, out)
        self.wl("close", item)
        self.assertNotIn("passed over", self.wl("readiness", self.parent))
        items = self.folded()
        items["NEW"] = {"id": "NEW", "title": "Late", "status": "todo",
                        "parent": self.parent}
        self.assertEqual(readiness.passed_over(
            items, items[self.parent], ["rick"]),
            [readiness.CHANGED, "NEW  Late: open (todo)"])

    def test_what_changed_after_a_forced_close(self):
        self.sponsors()
        bare, good = self.child("Bare"), self.finished("Good")
        self.wl("close", self.parent, "--force", actor="rick")

        def over(items):
            return readiness.passed_over(items, items[self.parent], ["rick"])
        self.assertEqual(over(self.folded()), [])
        # A new title or another open status changes nothing that matters.
        self.wl("update", bare, "--title", "Renamed", "--status", "in_progress")
        self.assertEqual(over(self.folded()), [])
        self.wl("reopen", good)
        self.assertEqual(over(self.folded()), [
            readiness.CHANGED, bare + "  Renamed: open (in progress)",
            good + "  Good: open (todo)"])

    def test_a_second_failing_check_after_a_force_is_a_change(self):
        self.sponsors()
        red = self.finished("Red", evidence=(NEW, "fail"))
        self.wl("close", self.parent, "--force", actor="rick")
        self.assertNotIn("passed over", self.wl("readiness", self.parent))
        self.checkpoint(red, evidence=(NEW, "fail"), check="lint")
        self.assertIn("passed over: %s  Red: evidence failing at a41c0d20: "
                      "lint, pytest" % red, self.wl("readiness", self.parent))

    def many(self, count, status="done"):
        """A parent with `count` subtasks, each in order when done."""
        items = {"P": {"id": "P", "status": "done"}}
        for n in range(count):
            iid = "01J8X0M2QQ4T7N0B6V5C3D%04d" % n
            items[iid] = {"id": iid, "parent": "P", "title": "T" * 80,
                          "status": status, "checkpoint_history": [{
                              "revision": {"sha": NEW}, "held_by": "ada",
                              "evidence": [{"check": "t", "result": "pass",
                                            "revision": NEW}],
                              "verdicts": [{"kind": "verdict", "by": "bea",
                                            "result": "pass",
                                            "revision": NEW}]}]}
        return items

    def move(self, item, sha=OLD):
        rec = item["checkpoint_history"][0]
        rec["revision"]["sha"] = sha
        for row in rec["evidence"] + rec["verdicts"]:
            row["revision"] = sha

    def test_any_change_after_an_approval_shows_at_any_size(self):
        for count in (1, 3, 150):
            for change in ("moved", "added", "added canceled", "canceled",
                           "gone"):
                with self.subTest(count=count, change=change):
                    items = self.many(count)
                    items["P"]["close_approval"] = {
                        "by": "rick",
                        "digest": readiness.subtask_digest(items, "P", True)}

                    def over():
                        return readiness.passed_over(items, items["P"], ["rick"])
                    self.assertEqual(over(), [])
                    last = max(i for i in items if i != "P")
                    if change == "moved":
                        self.move(items[last])
                    elif change == "added":
                        items["Z"] = dict(items[last], id="Z")
                    elif change == "added canceled":
                        items["Z"] = dict(items[last], id="Z",
                                          status="cancelled")
                    elif change == "canceled":
                        items[last]["status"] = "cancelled"
                    else:
                        items[last]["parent"] = "elsewhere"
                    self.assertEqual(over(), [readiness.CHANGED])
                    self.assertIn("  passed over: " + readiness.CHANGED,
                                  readiness.close_words(items, items["P"],
                                                        ["rick"]))

    def test_a_parent_record_without_a_digest_is_no_record(self):
        items = self.many(2)
        items["P"]["close_approval"] = {"by": "rick", "at": "2026-12-22"}
        self.assertEqual(readiness.passed_over(items, items["P"], ["rick"]),
                         [readiness.NO_APPROVAL])

    def test_a_long_resolution_keeps_the_missing_approval(self):
        self.sponsors()
        bare = self.child("Bare")
        self.wl("close", self.parent, "--force", "--resolution", "r" * 2990,
                actor="rick")
        self.assertEqual(self.shown()["close_forced"]["over"],
                         [readiness.NO_APPROVAL])
        self.assertEqual(self.shown()["close_forced"]["more"], 1)
        self.assertEqual(self.folded()[bare]["status"], "todo")

    def test_partial_evidence_closes_and_the_stale_check_is_named(self):
        self.sponsors()
        item = self.finished("Mixed", sha=OLD, evidence=(OLD, "pass"))
        self.checkpoint(item, evidence=(NEW, "pass"), check="lint",
                        verdict=(NEW, "pass", "bea"))
        self.wl("close", self.parent, "--approve", actor="rick")
        out = self.wl("readiness", self.parent)
        self.assertIn("Evidence: partial at a41c0d20; pytest at 8996527e, stale",
                      out)
        self.assertNotIn("passed over", out)

    def test_a_long_resolution_fits_on_a_large_parent(self):
        for n in range(80):
            self.child("A subtask with a fairly long title, number %d" % n)
        self.wl("close", self.parent, "--force", "--resolution", "r" * 2500)
        got = self.shown()
        self.assertEqual(len(got["resolution"]), 2500)
        forced = got["close_forced"]
        self.assertEqual(len(forced["over"]) + forced["more"], 80)

    def test_a_large_parent_is_closed_and_the_rest_is_counted(self):
        self.sponsors()
        for n in range(45):
            self.child("A subtask with a fairly long title, number %d" % n)
        self.wl("close", self.parent, "--force", actor="rick")
        forced = self.shown()["close_forced"]
        self.assertGreater(forced["more"], 0)
        # The rest of the event is room for the audit's result (O-004).
        self.assertLessEqual(len(json.dumps(
            forced["over"][1:], separators=(",", ":"))), 2500)
        # 45 open subtasks and the missing approval.
        self.assertEqual(len(forced["over"]) + forced["more"], 46)
        self.assertNotIn("passed over", self.wl("readiness", self.parent))

    def test_a_forced_cancellation_is_recorded(self):
        self.sponsors()
        bare = self.child("Bare")
        self.wl("close", self.parent, "--status", "cancelled", "--force")
        forced = self.shown()["close_forced"]
        self.assertEqual((forced["by"], forced["over"]),
                         ("ada", [bare + "  Bare: open (todo)"]))

    def test_a_canceled_parent_stays_canceled_when_the_tracker_says_done(self):
        self.finished("Good")
        self.wl("close", self.parent, "--status", "cancelled")
        args = ("ingest", self.parent, "--system", "github", "--key", "7",
                "--rev", "r1", "--rev-ts-ms", "1900000000000",
                "--set", "status=done")
        before = self.log()
        self.assertIn("stays cancelled", self.run_wl(*args).stderr)
        self.assertEqual(self.log(), before)
        self.wl(*args, "--set", "title=Renamed")
        got = self.shown()
        self.assertEqual((got["status"], got["title"]), ("cancelled", "Renamed"))

    def test_the_case_of_a_revision_does_not_matter(self):
        self.sponsors()
        self.finished("Good", sha=NEW.upper())
        self.wl("close", self.parent, "--approve", actor="rick")
        self.assertNotIn("passed over", self.wl("readiness", self.parent))
        items = {i["id"]: i for i in json.loads(self.wl("fold"))}
        for rec in items.values():
            for row in rec.get("checkpoint_history") or []:
                row["revision"]["sha"] = NEW
        self.assertEqual(readiness.passed_over(
            items, items[self.parent], ["rick"]), [])

    def test_the_words_that_accept_the_work(self):
        self.sponsors()
        for word in readiness.ACCEPTS:
            self.finished(word, verdict=(NEW, word.capitalize() + ".", "bea"))
        self.wl("close", self.parent, "--approve", actor="rick")

    def test_a_status_conflict_cannot_close_a_parent(self):
        self.sponsors()
        self.finished("Good")
        self.wl("conflict", self.parent, "--field", "status", "--local", "todo",
                "--remote", "done", "--remote-rev", "r1")
        before = self.log()
        p = self.run_wl("resolve", self.parent, "--field", "status",
                        "--take", "remote", actor="ada")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("only `worklog close` sets a parent done", p.stderr)
        self.assertEqual(self.log(), before)
        # The same for a value chosen after a combine, or a sponsor's override.
        p = self.run_wl("resolve", self.parent, "--field", "status", "--value",
                        "done", "--reason", "it is finished", actor="rick")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("only `worklog close` sets a parent done", p.stderr)
        self.assertEqual(self.log(), before)
        self.wl("resolve", self.parent, "--field", "status", "--take", "local")

    def test_combine_reports_a_parent_a_worker_closed(self):
        """The worker's copy named no sponsor, so its own check passed."""
        self.finished("Good")
        with tempfile.TemporaryDirectory() as worker:
            os.makedirs(os.path.join(worker, ".work"))
            log = os.path.join(worker, ".work", "todo.jsonl")
            shutil.copy(os.path.join(self.dir, ".work", "todo.jsonl"), log)
            p = subprocess.run([sys.executable, self.wl_path, "--actor", "bea",
                                "close", self.parent], cwd=worker,
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.sponsors()
            out = self.wl("combine", "bea=" + log)
        self.assertIn(self.parent + " is a parent, closed over:\n"
                      "  no sponsor's approval\n"
                      "  to undo: worklog reopen " + self.parent, out)
        self.assertIn("passed over: no sponsor's approval",
                      self.wl("readiness", self.parent))

    def test_a_nested_subtask_is_judged_and_a_cancelled_one_is_not(self):
        self.sponsors()
        middle = self.child("Middle")
        leaf = self.child("Leaf", middle)
        dropped = self.child("Dropped")
        self.wl("close", dropped, "--status", "cancelled")
        self.wl("close", leaf)
        self.wl("close", middle, "--force", actor="rick")
        err = self.refused("--approve", actor="rick")
        self.assertIn(leaf, err)
        self.assertNotIn(middle, err)
        self.assertNotIn(dropped, err)
        self.wl("close", self.parent, "--status", "cancelled")

    def test_approve_needs_a_parent_closed_as_done(self):
        self.sponsors()
        leaf = self.child("Leaf")
        p = self.run_wl("close", leaf, "--approve", actor="rick")
        self.assertIn("has no subtasks", p.stderr)
        self.wl("close", leaf)
        self.assertIn("as done", self.refused("--status", "cancelled", "--approve",
                                              actor="rick"))


class TaskClose(Workspace):
    """Q-005: a task with acceptance criteria closes on current evidence."""

    sponsors = Close.sponsors

    def task(self):
        return self.wl("add", "Write it", "--acceptance-criteria", "It runs")

    def refused(self, item, *args, actor="ada"):
        before = self.log()
        p = self.run_wl("close", item, *args, actor=actor)
        self.assertNotEqual(p.returncode, 0, p.stdout)
        self.assertEqual(self.log(), before, "a refused close writes nothing")
        return p.stderr

    def closed(self, item, *args, actor="ada"):
        self.wl("close", item, *args, actor=actor)
        got = json.loads(self.wl("show", item))
        self.assertEqual(got["status"], "done")
        return got

    def test_missing_evidence_refuses_where_a_sponsor_is_named(self):
        self.closed(self.task())
        self.sponsors()
        item = self.task()
        err = self.refused(item)
        self.assertIn(item + "  Write it: evidence none", err)
        self.assertIn("worklog checkpoint", err)
        self.checkpoint(item, evidence=(NEW, "pass"))
        self.assertNotIn("close_forced", self.closed(item))

    def test_stale_or_failing_evidence_always_refuses(self):
        for configured in (False, True):
            for row, words in (((OLD, "pass"), "evidence stale: pytest at 8996527e"),
                               ((NEW, "fail"), "evidence failing at a41c0d20: pytest")):
                with self.subTest(sponsors=configured, words=words):
                    if configured:
                        self.sponsors()
                    item = self.task()
                    self.checkpoint(item, evidence=row)
                    self.assertIn(words, self.refused(item))

    def test_an_item_without_criteria_or_a_canceled_one_needs_none(self):
        self.sponsors()
        self.assertNotIn("close_forced", self.closed(self.wl("add", "Chore")))
        self.wl("close", self.task(), "--status", "cancelled")

    def test_only_the_sponsor_forces_and_it_is_recorded(self):
        item = self.task()
        self.checkpoint(item, evidence=(NEW, "fail"))
        self.assertEqual(self.closed(item, "--force")["close_forced"]["by"], "ada")
        self.sponsors()
        item = self.task()
        self.assertIn("only the sponsor may force", self.refused(item, "--force"))
        forced = self.closed(item, "--force", actor="rick")["close_forced"]
        self.assertEqual(forced["over"], [item + "  Write it: evidence none"])
        # It never was a parent, so no subtask changed after its close.
        self.assertNotIn("passed over", self.wl("readiness", item))

    def test_no_other_command_sets_it_done(self):
        self.sponsors()
        item = self.task()
        self.wl("conflict", item, "--field", "status", "--local", "todo",
                "--remote", "done", "--remote-rev", "r1")
        before = self.log()
        p = self.run_wl("resolve", item, "--field", "status", "--take", "remote")
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(self.log(), before)
        self.assertIn("acceptance criteria without current evidence", p.stderr)
        done = ("--system", "github", "--key", "7", "--rev", "r1",
                "--rev-ts-ms", "1900000000000", "--set", "status=done")
        p = self.run_wl("ingest", item, *done)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("it stays todo", p.stderr)
        self.assertEqual(json.loads(self.wl("show", item))["status"], "todo")
        ready = self.task()
        self.checkpoint(ready, evidence=(NEW, "pass"))
        self.wl("ingest", ready, *done, "--allow-done")
        self.assertEqual(json.loads(self.wl("show", ready))["status"], "done")
        # Neither command can drop the criteria or set done another way.
        for args in (("ingest", item, *done, "--set", "acceptance_criteria="),
                     ("update", item, "--status", "done")):
            self.assertNotEqual(self.run_wl(*args).returncode, 0)

    def test_a_task_needs_no_verdict_and_may_have_partial_evidence(self):
        self.sponsors()
        item = self.task()
        self.checkpoint(item, sha=OLD, evidence=(OLD, "pass"))
        self.checkpoint(item, evidence=(NEW, "pass"), check="lint")
        self.assertEqual(readiness.assess(json.loads(
            self.wl("show", item)))["evidence"], "partial")
        self.assertNotIn("close_forced", self.closed(item))

    def test_combine_reports_a_task_a_worker_closed(self):
        self.sponsors()
        plain, forced = self.task(), self.task()
        self.checkpoint(forced, evidence=(NEW, "fail"))
        worker = os.path.join(self.dir, "worker")
        os.makedirs(os.path.join(worker, ".work"))
        shutil.copy(os.path.join(self.dir, ".work", "todo.jsonl"),
                    os.path.join(worker, ".work", "todo.jsonl"))
        for item, actor, args in ((plain, "bea", ()),
                                  (forced, "rick", ("--force",))):
            p = subprocess.run(
                [sys.executable, self.wl_path, "--actor", actor, "close", item,
                 *args], cwd=worker, capture_output=True, text=True,
                env=dict(os.environ, WORKLOG_NO_SESSION_WARN="1"))
            self.assertEqual(p.returncode, 0, p.stderr)
        out = self.wl("combine", "bea=" + os.path.join(
            worker, ".work", "todo.jsonl"))
        self.assertIn("%s was closed over:\n  %s  Write it: evidence none"
                      % (plain, plain), out)
        self.assertNotIn(forced + " was closed over", out)


class TrackerClose(_td.Sandbox):
    """US-042 (#119): a parent closed in the tracker is reported."""

    def setUp(self):
        super().setUp()
        self.parent = self.wl("add", "Parent", "--level", "story").strip()
        self.kid = self.wl("add", "Kid", "--parent", self.parent).strip()
        self.sync("--push-only")

    def close_remote(self, *items):
        for item in items:
            self.fake("close", self.show(item)["external"]["key"], "done")

    def test_the_report_names_the_parent_the_subtask_and_what_happened(self):
        self.close_remote(self.parent)
        dry = self.sync("--dry-run")
        self.assertIn("closed in the tracker over:", dry)
        out = self.sync("--push-only")
        self.assertRegex(out, r"Parent — closed locally\n"
                              r"    closed in the tracker over:\n"
                              r"      %s  Kid: open \(todo\)\n"
                              r"    to undo: worklog reopen %s" % (self.kid, self.parent))
        forced = self.show(self.parent)["close_forced"]
        self.assertEqual(forced["by"], "the tracker")
        self.assertTrue(forced["via"])
        self.assertEqual(forced["over"], [self.kid + "  Kid: open (todo)"])
        with open(os.path.join(self.dir, ".work", "sync-state.json"),
                  encoding="utf-8") as fh:
            self.assertNotIn("closed_in_tracker", json.load(fh))

    def test_a_task_closed_without_evidence_is_reported(self):
        with open(os.path.join(self.dir, ".work", "config.yml"), "w",
                  encoding="utf-8") as fh:
            fh.write("handoff:\n  sponsors: [rick]\n")
        self.wl("update", self.kid, "--acceptance-criteria", "It runs")
        self.close_remote(self.kid)
        want = "closed in the tracker over:\n      %s  Kid: evidence none" % self.kid
        self.assertIn(want, self.sync("--dry-run"))
        self.assertIn(want, self.sync("--push-only"))
        got = self.show(self.kid)
        self.assertEqual((got["status"], got["close_forced"]["by"]),
                         ("done", "the tracker"))

    def test_a_long_list_points_to_readiness(self):
        for n in range(45):
            self.wl("add", "A subtask with a fairly long title, number %d" % n,
                    "--parent", self.parent)
        self.close_remote(self.parent)
        out = self.sync("--push-only")
        self.assertRegex(out, r"and \d+ more\n    to see all: worklog readiness "
                         + self.parent)

    def test_a_subtask_the_tracker_closed_too_is_not_open(self):
        self.close_remote(self.parent, self.kid)
        self.assertNotIn("closed in the tracker over", self.sync("--push-only"))
        self.assertNotIn("close_forced", self.show(self.parent))

    def test_an_interrupted_sync_leaves_no_way_in(self):
        seen = []

        def stop(*_args, **_kw):
            seen.append(dict(run.state["closed_in_tracker"]))
            raise KeyboardInterrupt
        run = types.SimpleNamespace(
            dry_run=False, state={}, remote_closed=[("P", "k", "")],
            _save_state=lambda: seen.append(dict(run.state)), worklog=stop,
            _keep_waiting=lambda waiting: None)
        with self.assertRaises(KeyboardInterrupt):
            sync_dispatch.Dispatcher.apply_remote_closes(run, {})
        self.assertEqual(seen[1], {"pid": os.getpid(), "items": ["P"]})
        self.assertEqual(seen[-1], {})

    def test_a_pull_of_a_closed_parent_does_not_fail(self):
        """Sync mirrors the close before it pulls, so ingest never has to."""
        with open(os.path.join(self.dir, ".work", "config.yml"), "w",
                  encoding="utf-8") as fh:
            fh.write("handoff:\n  sponsors: [rick]\n")
        self.sync()
        self.close_remote(self.parent)
        key = self.show(self.parent)["external"]["key"]
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        ticket = state["tickets"][key]
        self.assertTrue(ticket["closed"], "the fake reports it as done")
        ticket["item"]["title"], ticket["rev"] = "Renamed there", _td.FUTURE_REV
        with open(self.fake_state, "w", encoding="utf-8") as fh:
            json.dump(state, fh)
        out = self.sync()
        self.assertIn("closed locally", out)
        self.assertNotIn("ingest failed", out)
        self.assertNotIn("cursor not advanced", out)
        got = self.show(self.parent)
        self.assertEqual(got["status"], "done")
        self.assertEqual(got["title"], "Renamed there")
        self.assertEqual(got["close_forced"]["by"], "the tracker")

    def test_a_canceled_parent_does_not_stop_the_pull(self):
        self.sync()
        self.wl("close", self.kid)
        self.wl("close", self.parent, "--status", "cancelled")
        self.sync()
        key = self.show(self.parent)["external"]["key"]
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        ticket = state["tickets"][key]
        ticket["closed"], ticket["rev"] = True, _td.FUTURE_REV
        ticket["item"]["title"] = "Renamed there"
        with open(self.fake_state, "w", encoding="utf-8") as fh:
            json.dump(state, fh)
        out = self.sync()
        self.assertNotIn("ingest failed", out)
        self.assertNotIn("cursor not advanced", out)
        got = self.show(self.parent)
        self.assertEqual((got["status"], got["title"]),
                         ("cancelled", "Renamed there"))

    def test_an_item_this_log_does_not_hold_is_skipped(self):
        run = types.SimpleNamespace(remote_closed=[("gone", "k", "")],
                                    closed_over={})
        sync_dispatch.Dispatcher.note_parent_closes(run, [], [])
        self.assertEqual(run.closed_over, {})

    def test_children_close_before_parents_in_either_listed_order(self):
        items = [{"id": "P", "status": "todo"},
                 {"id": "C", "status": "todo", "parent": "P"},
                 {"id": "G", "status": "todo", "parent": "C"}]
        rows = [(i["id"], "k", "") for i in items]
        for listed in (rows, rows[::-1]):
            run = types.SimpleNamespace(remote_closed=list(listed), closed_over={})
            sync_dispatch.Dispatcher.note_parent_closes(run, items, [])
            self.assertEqual([r[0] for r in run.remote_closed], ["G", "C", "P"])
            self.assertEqual(run.closed_over, {})

    def test_with_a_sponsor_the_missing_approval_is_said(self):
        with open(os.path.join(self.dir, ".work", "config.yml"), "w",
                  encoding="utf-8") as fh:
            fh.write("handoff:\n  sponsors: [rick]\n")
        self.wl("close", self.kid, "--status", "cancelled")
        self.close_remote(self.parent)
        self.assertIn("no sponsor's approval",
                      self.sync("--push-only"))
        self.assertEqual(self.show(self.parent)["status"], "done")


if __name__ == "__main__":
    unittest.main()
