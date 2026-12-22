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
import fold  # noqa: E402
import test_combine  # noqa: E402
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
        item = self.wl("add", title, "--acceptance-criteria", "It runs",
                       "--owner", "ada")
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
        self.checkpoint(mine, evidence=(NEW, "pass"),
                        verdict=(NEW, "pass", "ada"))
        cases.append((mine, "the reviewer held the work"))
        nobody = self.wl("add", "Nobody", "--acceptance-criteria", "It runs")
        self.checkpoint(nobody, evidence=(NEW, "pass"),
                        verdict=(NEW, "pass", "bea"))
        cases.append((nobody, "nobody is recorded as holding the work"))
        for item, _why in cases:
            self.wl("close", item)
        out = self.audit(code=1)
        for item, why in cases:
            with self.subTest(why=why):
                part = out.split("fail: " + item)[1].split("\nfail:")[0]
                self.assertIn(why, part)
        self.assertIn("Result: failed, 6 of 6 closes failed", out)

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
        self.assertEqual(out.count("fail: " + self.parent), 2)
        self.assertIn("no longer done\n  the subtasks changed after the close",
                      out)
        self.assertIn("forced by rick", out)
        self.assertIn("no sponsor's approval", out)

    def test_a_later_change_of_sponsors_changes_no_result(self):
        self.sponsors()
        self.finished("Kid")
        self.wl("close", self.parent, "--approve", actor="rick")
        self.sponsors("[somebody]")
        self.assertIn("approved by the sponsor rick",
                      self.audit("--first", "1"))

    def test_a_forced_close_fails_without_acceptance_criteria_too(self):
        items = {"A": {"id": "A", "title": "Plain", "status": "todo"}}
        result = close_audit.judge(items, items["A"], {"ev": "0" * 26, "set": {
            "close_forced": {"by": "rick"}}})
        items["A"]["close_results"] = [result]
        ((_item, _result, why),), left_out, _none = close_audit.audit(
            close_audit.closes(items))
        self.assertEqual((why, left_out), (["forced by rick"], []))

    def test_a_counted_ticket_is_judged_past_the_target(self):
        item = self.task()
        self.wl("close", item)
        self.wl("close", self.task("Other"))
        self.wl("reopen", item)
        self.checkpoint(item, sha=OLD)
        self.wl("close", item, "--force")
        out = self.audit("--first", "1", code=1)
        self.assertIn("2 counted on 1 ticket,", out)
        self.assertIn("fail: " + item, out)
        self.assertNotIn("Other", out)

    def test_too_few_closes_is_not_a_pass(self):
        self.wl("close", self.task())
        self.assertIn("not finished, 19 more tickets needed", self.audit(code=3))
        self.assertIn("1 more ticket needed", self.audit("--first", "2", code=3))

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
        """It runs on every merge to main, so it must keep a reopened close,
        its date, and what the close saw."""
        self.wl("close", self.task())
        item = self.task("Late", verdict=None)
        self.wl("close", item)
        self.review(item)
        again = self.task("Again", verdict=None)
        self.wl("close", again)
        self.wl("reopen", again)
        self.sponsors()
        kid = self.finished("Kid")
        self.wl("close", self.parent, "--approve", actor="rick")
        self.wl("reopen", kid)
        self.wl("reopen", self.parent)
        before = self.audit(code=1)
        self.assertEqual(before.count("\nfail: "), 3)
        self.wl("compact", "--yes")
        self.assertNotIn('"op":"close"', self.log())
        self.assertEqual(self.audit(code=1), before)
        self.wl("link", item, "--system", "github", "--key", "7")
        self.wl("compact", "--yes")
        self.assertEqual(self.audit("--since", "2020-01-01", code=1), before)

    def review(self, item):
        self.checkpoint(item, evidence=(NEW, "pass"),
                        verdict=(NEW, "pass", "bea"))

    def test_a_reopened_close_still_counts(self):
        item = self.task(verdict=None)
        self.wl("close", item)
        self.wl("reopen", item)
        out = self.audit(code=1)
        self.assertRegex(out, "fail: %s  Good\\n.*, no longer done\\n"
                              "  no verdict" % item)
        self.review(item)
        self.wl("close", item)
        out = self.audit(code=1)
        self.assertIn("2 counted on 1 ticket,", out)
        self.assertIn("pass: " + item, out)

    def test_evidence_added_after_the_close_does_not_repair_it(self):
        item = self.task(verdict=None)
        self.wl("close", item)
        self.review(item)
        self.assertIn("no verdict", self.audit(code=1))
        self.wl("close", item)
        out = self.audit(code=1)
        self.assertIn("1 counted", out)
        self.assertIn("no verdict", out)

    def test_closing_one_ticket_again_is_not_a_second_ticket(self):
        item = self.task()
        for _ in range(2):
            self.wl("close", item)
            self.wl("reopen", item)
        out = self.audit("--first", "2", code=3)
        self.assertIn("2 counted on 1 ticket, target 2 tickets", out)
        self.assertIn("1 more ticket needed", out)

    def test_a_reopen_on_another_branch_does_not_hide_a_change(self):
        """The branch that reopened the parent had not seen the subtask
        change, so only the merged log shows both."""
        self.sponsors()
        kid = self.finished("Kid")
        self.wl("close", self.parent, "--approve", actor="rick")
        shared = self.log()
        self.checkpoint(kid, sha=OLD)
        change = self.log()[len(shared):]
        self.write_log(shared)
        self.wl("reopen", self.parent)
        self.assertIn("pass: " + self.parent, self.audit("--first", "1"))
        self.write_log(self.log() + change)
        for _ in range(2):
            out = self.audit(code=1)
            self.assertRegex(out, "fail: %s.*\\n.*, no longer done\\n"
                                  "  the subtasks changed after the close"
                             % self.parent)
            self.wl("compact", "--yes")

    def test_a_ticket_closed_many_times_keeps_every_failure(self):
        """A snapshot is not appended, so the 4096-byte limit of one event
        does not apply to it, and no result has to be dropped."""
        item = self.task("\u00e9" * 60, verdict=None)
        for _ in range(25):
            self.wl("close", item)
            self.wl("reopen", item)
        # A close event carries only its own result, however many stand.
        self.assertLess(max(map(len, self.log().splitlines())), 1500)
        before = self.audit(code=1)
        self.assertEqual(before.count("\nfail: "), 25)
        self.wl("compact", "--yes")
        self.assertGreater(max(map(len, self.log().splitlines())), 4096)
        self.assertEqual(self.audit(code=1), before)
        self.wl("close", item)
        self.assertEqual(self.audit(code=1).count("\nfail: "), 26)

    def test_a_task_that_gets_a_subtask_later_is_still_a_task(self):
        item = self.task()
        self.wl("close", item)
        self.child("Later", parent=item)
        self.assertIn("pass: " + item, self.audit("--first", "1"))

    def test_a_close_that_ingest_writes_is_the_same_line_everywhere(self):
        """Two machines that pull one change must write one line, so neither
        judges it, and the audit cannot pass."""
        item = self.wl("add", "Pulled", "--owner", "ada")
        args = ("ingest", item, "--system", "github", "--key", "7", "--rev",
                "2", "--rev-ts-ms", "1790000000000", "--set", "status=done")
        before = self.log()
        self.wl(*args)
        first = self.log()[len(before):]
        self.write_log(before)
        self.wl("update", item, "--acceptance-criteria", "It runs")
        self.checkpoint(item, evidence=(NEW, "pass"),
                        verdict=(NEW, "pass", "bea"))
        before = self.log()
        self.wl(*args)
        self.assertEqual(json.loads(self.log()[len(before):])["set"],
                         json.loads(first)["set"])
        self.assertNotIn("add", json.loads(first))
        self.assertNotIn("add", json.loads(self.log()[len(before):]))
        self.assertIn("Closed with no result to judge:\n  " + item,
                      self.audit(code=3))

    def write_log(self, text, name="todo"):
        with open(os.path.join(self.dir, ".work", name + ".jsonl"), "w",
                  encoding="utf-8") as fh:
            fh.write(text)

    def conflict(self, item, remote):
        self.wl("conflict", item, "--field", "status", "--local", "x",
                "--remote", remote, "--remote-rev", "2")
        self.wl("resolve", item, "--field", "status", "--take", "remote")

    def test_resolve_records_a_close_and_a_change_it_undoes(self):
        self.sponsors()
        item = self.task()
        self.conflict(item, "done")
        self.assertIn("pass: " + item, self.audit("--first", "1"))
        kid = self.finished("Kid")
        self.wl("close", self.parent, "--approve", actor="rick")
        self.wl("reopen", kid)
        self.conflict(self.parent, "todo")
        out = self.audit(code=1)
        self.assertRegex(out, "fail: %s.*\\n.*, no longer done\\n"
                              "  the subtasks changed after the close"
                         % self.parent)

    def test_one_branch_s_approval_does_not_settle_another_s(self):
        """Each approval is compared with the subtasks it covered."""
        self.sponsors()
        kid = self.finished("Kid")
        shared = self.log()
        self.wl("close", self.parent, "--approve", actor="rick")
        early = self.log()[len(shared):]
        self.write_log(shared)
        self.checkpoint(kid, sha=OLD, evidence=(OLD, "pass"),
                        verdict=(OLD, "pass", "bea"))
        self.wl("close", self.parent, "--approve", actor="rick")
        self.assertIn("pass: " + self.parent, self.audit("--first", "1"))
        self.write_log(self.log() + early)
        out = self.audit(code=1)
        self.assertEqual((out.count("fail: "), out.count("pass: ")), (1, 1))
        self.assertIn("the subtasks changed after the close", out)
        self.wl("reopen", self.parent)
        out = self.audit(code=1)
        self.assertEqual((out.count("fail: "), out.count("pass: ")), (1, 1))

    def test_a_close_with_no_result_stops_a_pass(self):
        """An older worklog, or a snapshot from before 0.25.3, records none."""
        self.wl("close", self.task())
        self.assertIn("Result: passed", self.audit("--first", "1"))
        old = "01J8X0M2QQ4T7N0B6V5C3D2E1F"
        self.write_log(json.dumps({
            "ev": old, "item": old, "op": "snapshot", "ts": "t", "actor": "a",
            "set": {"title": "Old", "status": "done", "level": "task",
                    "acceptance_criteria": "It runs"}}) + "\n", "done")
        for _ in range(2):
            out = self.audit("--first", "1", code=3)
            self.assertIn("Closed with no result to judge:\n"
                          "  %s  Old: closed 2024-09-28\n" % old
                          + "Result: not finished, 1 close recorded no result",
                          out)
            # A later event or a compaction does not move its date.
            self.assertIn("Result: passed",
                          self.audit("--first", "1", "--since", "2025-01-01"))
            self.wl("link", old, "--system", "github", "--key", "7")
            self.wl("compact", "--yes")
        self.wl("close", old)
        self.assertIn("no result to judge", self.audit("--first", "1", code=3))

    def test_an_older_worklog_s_close_shows_in_either_order(self):
        """Two branches close one task, one of them with an older worklog."""
        item = self.task()
        shared = self.log()
        self.wl("close", item)
        new = self.log()[len(shared):]
        event = json.loads(new)
        del event["add"]
        for ev in ("0" * 26, "7" + "0" * 25):
            old = json.dumps(dict(event, ev=event["ev"][:10] + ev[10:]
                                  if ev[0] == "0" else ev[:1] + event["ev"][1:]
                                  )) + "\n"
            with self.subTest(ev=ev):
                self.write_log(shared + new + old)
                for _ in range(2):
                    out = self.audit("--first", "1", code=3)
                    self.assertIn("pass: " + item, out)
                    self.assertIn("no result to judge:\n  " + item, out)
                    self.wl("compact", "--yes")
                self.write_log("", "done")

    def test_only_close_sets_an_item_done(self):
        p = self.run_wl("update", self.task(), "--status", "done")
        self.assertEqual(p.returncode, 2)
        self.assertIn("invalid choice: 'done'", p.stderr)

    def test_a_close_that_is_canceled_later_still_counts(self):
        item = self.task()
        self.wl("close", item)
        self.wl("close", item, "--status", "cancelled")
        self.assertRegex(self.audit("--first", "1"),
                         "pass: %s.*\\n.*, no longer done" % item)

    def test_a_result_that_cannot_be_read_stops_a_pass(self):
        item = self.task()
        self.wl("close", item)
        log = self.log()
        ev = "01J8X0M2QQ4T7N0B6V5C3D2E1F"
        for bad in ("x", {"ev": ev}, {"ev": ev, "kind": "task", "rev": 7,
                                      "against": ["no verdict"]},
                    {"ev": ev, "kind": "none", "against": [], "why": 7},
                    {"kind": "task"}, {"ev": ev, "kind": "task"},
                    {"ev": ev, "kind": "other", "against": []},
                    {"ev": ev, "kind": "task", "against": "no"},
                    {"ev": ev, "kind": "task", "against": [], "why": "ok"},
                    {"ev": ev, "kind": "parent", "against": [], "why": "ok"}):
            with self.subTest(bad=bad):
                rows = [json.loads(line) for line in log.splitlines()]
                rows[-1]["add"]["close_results"].append(bad)
                self.write_log("".join(json.dumps(row) + "\n" for row in rows))
                p = self.run_wl("audit", "--first", "1")
                self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
                self.assertIn("Good: close result %r" % (bad,), p.stdout)

    def test_a_result_fits_beside_the_longest_record_of_a_force(self):
        self.sponsors()
        for n in range(30):
            self.child("\u00e9" * 60 + str(n))
        self.wl("close", self.parent, "--force", "--resolution", "x" * 2000,
                actor="rick")
        out = self.audit(code=1)
        self.assertIn("forced by rick", out)
        self.assertIn("no sponsor's approval", out)
        self.assertLessEqual(max(map(len, self.log().splitlines())), 4095)
        self.assertLessEqual(len(json.dumps(close_audit._clip("\u00e9" * 500))),
                             close_audit.TEXT_BYTES)

    def test_this_repository_s_own_logs_can_be_audited(self):
        root = os.path.join(HERE, "..")
        work = [os.path.join(root, ".work", name + ".jsonl")
                for name in ("todo", "done", "archive")]
        harness = os.path.join(root, "docs", "harness-handoff",
                               "roadmap-work", "todo.jsonl")
        for paths in (work, [harness], work + [harness]):
            done = [i["id"] for i in fold.fold(paths).items.values()
                    if i.get("status") == "done"]
            lines, _code = close_audit.run(paths, target=5000)
            named = "\n".join(lines)
            self.assertTrue(done)
            self.assertEqual([i for i in done if i not in named], [])

    def test_other_logs_can_be_read_together(self):
        self.wl("close", self.task())
        other = os.path.join(self.dir, "other.jsonl")
        os.rename(os.path.join(self.dir, ".work", "todo.jsonl"), other)
        self.wl("close", self.task("Second"))
        args = ("--log", other, "--log", ".work/todo.jsonl", "--first", "2")
        self.assertIn("2 counted", self.audit(*args))
        with open(other, "a", encoding="utf-8") as fh:
            fh.write("not json\n")
        p = self.run_wl("audit", *args)
        self.assertEqual(p.returncode, 2)
        self.assertRegex(p.stdout, r"Could not read:\n  .*other.jsonl:\d+: ")
        self.assertIn("Result: no result", p.stdout)
        self.wl("close", self.task("Third", verdict=None))
        p = self.run_wl("audit", *args[:-1], "3")
        self.assertEqual(p.returncode, 1)
        self.assertIn("Could not read:", p.stdout)

    def test_bad_input_is_refused(self):
        for args, words in ((("--since", "yesterday"), "YYYY-MM-DD"),
                            (("--since", "2026-02-31"), "not a real date"),
                            (("--first", "0"), "1 or more"),
                            (("--log", "nowhere"), "no log at nowhere")):
            with self.subTest(args=args):
                self.assertIn(words, self.audit(*args, code=2))


class TrackerClosed(tr._td.Sandbox):
    """A close made in the tracker reaches the log through a real sync."""

    def setUp(self):
        super().setUp()
        self.parent = self.wl("add", "Parent", "--level", "story").strip()
        self.kid = self.wl("add", "Kid", "--parent", self.parent).strip()

    def test_a_close_that_sync_finds_is_judged(self):
        self.wl("update", self.kid, "--acceptance-criteria", "It runs",
                "--owner", "ada")
        self.wl("--actor", "ada", "checkpoint", self.kid, "--url", tr.URL + NEW, "--sha", NEW,
                "--baseline-revision", NEW, "--baseline-command", "pytest",
                "--baseline-result", "green", "--next-action", "close it",
                "--override-gate", "test fixture",
                "--evidence-check", "pytest", "--evidence-revision", NEW,
                "--evidence-result", "pass", "--verdict-kind", "verdict",
                "--verdict-revision", NEW, "--verdict-result", "pass",
                "--verdict-by", "bea")
        bare = self.wl("add", "Bare", "--acceptance-criteria", "It runs",
                       "--owner", "ada").strip()
        self.sync("--push-only")
        for item in (self.kid, bare, self.parent):
            self.fake("close", self.show(item)["external"]["key"], "done")
        self.sync("--push-only")
        paths = [os.path.join(self.dir, ".work", name + ".jsonl")
                 for name in ("todo", "done", "archive")]
        lines, code = close_audit.run(paths, target=3)
        out = "\n".join(lines)
        self.assertEqual(code, close_audit.FAILED)
        self.assertIn("pass: " + self.kid, out)
        self.assertRegex(out, "fail: %s.*\\n.*\\n  evidence none\\n  no verdict"
                         % bare)
        self.assertRegex(out, "fail: %s.*\\n.*\\n  no sponsor's approval"
                         % self.parent)

    def edit_tickets(self, change):
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        change(state["tickets"])
        with open(self.fake_state, "w", encoding="utf-8") as fh:
            json.dump(state, fh)

    def close_ticket(self):
        """Closed after the cursor: the tracker's times are whole seconds."""
        key = self.show(self.kid)["external"]["key"]
        self.edit_tickets(lambda tickets: tickets[key].update(
            closed=True, rev=tr._td.FUTURE_REV))

    def results(self, item):
        return self.show(item).get("close_results") or []

    def test_a_close_the_listing_missed_is_still_closed_and_judged(self):
        """The listing fails and the pull works, so only the pull sees it."""
        self.sync("--push-only")
        self.close_ticket()
        self.fake("_fail_next_pull", "1")
        out = self.sync()
        self.assertRegex(out, "Kid \u2014 closed locally")
        self.assertEqual([r["kind"] for r in self.results(self.kid)], ["none"])
        self.assertEqual(self.show(self.kid)["status"], "done")
        self.assertEqual(self.ingest_events(), [])

    def sync_state(self):
        with open(os.path.join(self.dir, ".work", "sync-state.json"),
                  encoding="utf-8") as fh:
            return json.load(fh)

    def missed_close(self, refuse=True):
        """A run whose listing fails, whose pull sees the close, and whose
        `worklog close` is refused."""
        real = os.path.join(self.dir, "bin", "wiki-ticket", "worklog")
        with open(real, encoding="utf-8") as fh:
            text = fh.read()
        if refuse:
            with open(real, "w", encoding="utf-8") as fh:
                fh.write(text.replace("def cmd_close(a):\n", "def cmd_close(a):\n"
                                      "    sys.exit('refused')\n", 1))
        self.fake("_fail_next_pull", "1")
        out = self.sync("--pull-only")
        with open(real, "w", encoding="utf-8") as fh:
            fh.write(text)
        return out

    def test_a_pulled_close_that_fails_is_named_and_tried_every_run(self):
        self.sync()
        key = self.show(self.kid)["external"]["key"]
        self.close_ticket()
        for _ in range(2):
            self.assertIn("remote %s is closed but could not close locally"
                          % key, self.missed_close())
            self.assertEqual(self.sync_state()["unclosed"], {self.kid: key})
            self.assertEqual(self.show(self.kid)["status"], "todo")
        self.assertIn("Kid \u2014 closed locally", self.missed_close(False))
        self.assertEqual(self.sync_state()["unclosed"], {})
        self.assertEqual(len(self.results(self.kid)), 1)

    def test_a_waiting_close_is_dropped_when_the_ticket_is_reopened(self):
        self.sync()
        key = self.show(self.kid)["external"]["key"]
        self.close_ticket()
        self.missed_close()
        self.edit_tickets(lambda tickets: tickets[key].update(closed=False))
        self.missed_close(False)
        self.assertEqual(self.sync_state()["unclosed"], {})
        self.assertEqual(self.show(self.kid)["status"], "todo")

    def test_a_waiting_close_whose_ticket_is_gone_is_named_and_kept(self):
        self.sync()
        key = self.show(self.kid)["external"]["key"]
        self.close_ticket()
        self.missed_close()
        self.edit_tickets(lambda tickets: tickets.pop(key))
        self.assertIn("could not read remote %s, whose close" % key,
                      self.missed_close(False))
        self.assertEqual(self.sync_state()["unclosed"], {self.kid: key})

    def test_a_canceled_item_stays_canceled_and_the_report_says_so(self):
        self.sync()
        self.wl("close", self.kid, "--status", "cancelled")
        self.close_ticket()
        self.assertIn("is done, and the item stays cancelled",
                      self.sync("--pull-only"))


class Combined(unittest.TestCase):
    def test_a_worker_s_close_keeps_the_worker_s_result(self):
        ws = test_combine.Workspace()
        ws.setUp()
        self.addCleanup(ws.doCleanups)
        item = ws.ok(ws.coord, "rick", "add", "Task", "--owner", "ada",
                     "--acceptance-criteria", "It runs")
        worker = ws.worker("w1")
        ws.ok(worker, "ada", "close", item, "--force")
        self.assertEqual(ws.combine(("worker-1", worker)).returncode, 0)
        lines, code = close_audit.run([ws.log(ws.coord)], target=1)
        self.assertEqual(code, close_audit.FAILED)
        self.assertIn("  no verdict", lines)


if __name__ == "__main__":
    unittest.main()
