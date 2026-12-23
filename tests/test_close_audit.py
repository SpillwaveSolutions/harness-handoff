#!/usr/bin/env python3
"""O-004: every close cites evidence for the revision it covers. The Release 2
exit is 20 closes that all pass `worklog audit`."""
import itertools
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "bin", "wiki-ticket"))
import close_audit  # noqa: E402
import compact  # noqa: E402
import fold  # noqa: E402
import readiness  # noqa: E402
import ulid  # noqa: E402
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
        result = close_audit.judge_close(items, items["A"], {"ev": "0" * 26, "set": {
            "close_forced": {"by": "rick"}}})
        items["A"]["close_results"] = [result]
        ((_item, _result, why),), left_out, _none, _later = close_audit.count_closes(
            close_audit.every_close(items))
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
        self.assertIn("Not judged: 1 later close, past the target\n", out)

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

    def test_ingest_leaves_out_a_done_status_unless_told(self):
        item = self.wl("add", "Pulled", "--owner", "ada")
        args = ("ingest", item, "--system", "github", "--key", "7", "--rev",
                "2", "--rev-ts-ms", "1900000000000", "--set", "status=done")
        before = self.log()
        p = self.run_wl(*args)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("Use `worklog close`", p.stderr)
        self.assertIn("it stays todo", p.stderr)
        self.assertEqual(self.log(), before)
        self.wl(*args, "--set", "title=Renamed")
        got = json.loads(self.wl("show", item))
        self.assertEqual((got["status"], got["title"]), ("todo", "Renamed"))
        args = [*args[:7], "3", *args[8:]]      # a new change in the tracker
        p = self.run_wl(*args, "--allow-done")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("done with no close result", p.stderr)
        self.assertEqual(json.loads(self.wl("show", item))["status"], "done")
        before = self.log()
        args[7] = "4"
        for flag in ((), ("--allow-done",)):
            p = self.run_wl(*args, *flag)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("is done already", p.stderr)
            self.assertEqual(self.log(), before)

    def test_a_close_that_ingest_writes_is_the_same_line_everywhere(self):
        """Two machines that pull one change must write one line, so neither
        judges it, and the audit cannot pass."""
        item = self.wl("add", "Pulled", "--owner", "ada")
        args = ("ingest", item, "--system", "github", "--key", "7", "--rev",
                "2", "--rev-ts-ms", "1790000000000", "--set", "status=done",
                "--allow-done")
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
        self.assertIn("No result to judge:\n  " + item,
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
            self.assertIn("No result to judge:\n"
                          "  %s  Old: an older version compacted it, which can "
                          "hide a close. Its last event then was on 2024-09-28\n"
                          % old
                          + "Result: not finished, 1 without a result",
                          out)
            self.assertIn("Result: passed", self.audit(
                "--first", "1", "--since", out.split("--since ")[1].strip()))
            # A later event or a compaction does not move its date.
            self.assertIn("Result: passed",
                          self.audit("--first", "1", "--since", "2025-01-01"))
            self.wl("link", old, "--system", "github", "--key", "7")
            self.wl("compact", "--yes")
        self.wl("close", old)
        self.assertIn("No result to judge", self.audit("--first", "1", code=3))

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
                    self.assertIn("No result to judge:\n  " + item, out)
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

    def test_an_older_worklog_s_snapshot_shows_in_either_order(self):
        """It closed the task and compacted, and recorded neither."""
        item = self.task()
        shared = self.log()
        self.wl("close", item)
        new = self.log()
        state = fold.fold([os.path.join(self.dir, ".work", "todo.jsonl")])
        state = {k: v for k, v in state.items[item].items()
                 if k not in ("id", "close_results")}
        first, last = (json.loads(line)["ev"] for line in
                       (shared.splitlines()[-1], new.splitlines()[-1]))
        for through in (first, last[:-1] + "Z", "7" + "0" * 25):
            with self.subTest(through=through):
                self.write_log(new)
                self.write_log(json.dumps({
                    "ev": "7" + "1" * 25, "through": through, "item": item,
                    "op": "snapshot", "ts": "2026-12-22T20:00:00Z",
                    "actor": "compactor", "set": state}) + "\n", "done")
                for _ in range(2):
                    out = self.audit("--first", "1", code=3)
                    self.assertIn("No result to judge:\n  " + item, out)
                    self.wl("compact", "--yes")

    def test_no_older_snapshot_hides_what_another_one_hid(self):
        """Two older worklogs compact one task, and it then closes well."""
        item = self.task()
        state = fold.fold([os.path.join(self.dir, ".work", "todo.jsonl")])
        state = {k: v for k, v in state.items[item].items() if k != "id"}
        created = json.loads(self.log().splitlines()[-1])["ev"]

        def snapshot(n, status):
            return json.dumps({
                "ev": "7%d" % n + "1" * 24, "item": item, "op": "snapshot",
                "through": created[:-1] + "XYZ"[n], "actor": "compactor",
                "ts": "2026-12-22T20:00:00Z",
                "set": dict(state, status=status)}) + "\n"
        base = self.log()
        for statuses in (("done", "todo"), ("todo", "done"), ("todo",)):
            with self.subTest(statuses=statuses):
                self.write_log("", "done")
                self.write_log(base + "".join(
                    snapshot(n, status) for n, status in enumerate(statuses)))
                if statuses[-1] == "done":
                    self.wl("reopen", item)
                self.wl("close", item)
                for _ in range(2):
                    out = self.audit("--first", "1", code=3)
                    self.assertEqual(out.count("an older version compacted "
                                               "it"), len(statuses), out)
                    self.wl("compact", "--yes")

    def test_a_close_hidden_before_the_target_shows_past_it(self):
        """The mark has the date of the last event, not of the close."""
        hidden = self.task("Hidden")
        self.wl("close", self.task())
        self.assertIn("Result: passed", self.audit("--first", "1"))
        self.write_log(self.log() + json.dumps({
            "ev": "7" + "1" * 25, "through": "7" + "0" * 25, "item": hidden,
            "op": "snapshot", "ts": "2026-12-22T20:00:00Z",
            "actor": "compactor", "set": {"title": "Hidden", "level": "task",
                                          "status": "done"}}) + "\n")
        for _ in range(2):
            out = self.audit("--first", "1", code=3)
            self.assertIn("No result to judge:\n  " + hidden, out)
            self.assertNotIn("Not judged", out)
            self.wl("compact", "--yes")

    def test_a_merge_keeps_the_mark_of_a_hidden_close(self):
        """An older snapshot ends at a close with no result, which a newer
        snapshot from another branch knows as only that."""
        hidden = self.task("Hidden")
        self.wl("close", self.task())
        last = "7" + "0" * 25
        old = {"ev": "7" + "1" * 25, "through": last, "item": hidden,
               "op": "snapshot", "ts": "2026-12-22T20:00:00Z",
               "actor": "compactor", "set": {
                   "title": "Hidden", "level": "task", "status": "done"}}
        new = dict(old, ev="7" + "2" * 25, judged=True, set=dict(
            old["set"], close_results=[{"ev": last, "kind": "unrecorded"}]))
        base = self.log()
        for rows in ((old, new), (new, old)):
            for later in (last, last[:-1] + "1"):
                with self.subTest(first=rows[0]["ev"], later=later):
                    self.write_log("", "done")
                    self.write_log(base + "".join(
                        json.dumps(dict(row, through=later) if "judged" in row
                                   else row) + "\n" for row in rows))
                    for _ in range(2):
                        out = self.audit("--first", "1", code=3)
                        self.assertIn("No result to judge:\n  " + hidden, out)
                        self.wl("compact", "--yes")

    def test_a_join_loses_no_entry_and_no_flag(self):
        entry = {"ev": "A", "kind": "task", "why": "ok", "against": []}
        failed = dict(entry, against=["no verdict"])
        for flags in ({}, {"undone": True}, {"snapshot": True},
                      {"undone": True, "snapshot": True}):
            for others in ({}, {"undone": True}, {"snapshot": True}):
                got = fold._join_entries([dict(entry, **flags)],
                                         [dict(entry, **others)])
                self.assertEqual(got, [dict(entry, **flags, **{
                    k: v for k, v in others.items() if k not in flags})])
                self.assertEqual(fold._join_entries(got, got), got)
        pair = [dict(entry, undone=True), entry]
        want = [dict(entry, undone=True), dict(entry, snapshot=True)]
        for step in (1, -1):
            self.assertEqual(fold._join_entries(
                pair[::step], [dict(entry, snapshot=True)]), want[::step])
        self.assertEqual(fold._join_entries([entry], [failed, 7, [entry]]),
                         [entry, failed, 7, [entry]])

    def test_a_reissued_close_still_says_again(self):
        event = {"ev": "0" * 26, "item": "A", "op": "close", "again": True,
                 "ts": "2026-01-01T00:00:00Z", "actor": "ada",
                 "set": {"status": "done"}}
        self.assertTrue(compact._reissue(event, 1700000000000)["again"])

    def test_two_snapshots_of_one_item_survive_the_archive(self):
        """Two branches that each compacted leave two snapshots. The older
        one may hold the only record of a failed close, so moving the newer
        to the archive, or finding both there, must not drop it."""
        def snapshot(n, why):
            ev = "01J8X0M2QQ4T7N0B6V5C3D2E%dF" % n
            return {"ev": ev, "item": "I", "op": "snapshot", "actor": "a",
                    "ts": "2025-01-0%dT00:00:00Z" % n, "through": ev,
                    "judged": True, "set": {
                        "title": "Both", "status": "done", "level": "task",
                        "close_results": [{"ev": ev, "kind": "task", "rev": NEW,
                                           "why": "ok", "against": why}]}}
        old = json.dumps(snapshot(1, ["no verdict"])) + "\n"
        new = json.dumps(snapshot(2, [])) + "\n"
        for done, archive in ((new, old), ("", old + new), (old + new, "")):
            with self.subTest(done=done[:40], archive=archive[:40]):
                self.write_log(done, "done")
                self.write_log(archive, "archive")
                for _ in range(2):
                    out = self.audit("--first", "1", code=1)
                    self.assertEqual((out.count("\nfail: "),
                                      out.count("\npass: ")), (1, 1))
                    self.wl("add", "Something to compact")
                    self.wl("compact", "--yes")

    def test_three_snapshots_that_only_differ_together_still_compact(self):
        """The first one's close stands in the last, and the middle one, from
        another branch, was canceled. Only all three say it was undone."""
        def snapshot(n, status, results):
            ev = "01J8X0M2QQ4T7N0B6V5C3D2E%dF" % n
            return json.dumps({
                "ev": ev, "item": "I", "op": "snapshot", "actor": "a",
                "ts": "2025-01-0%dT00:00:00Z" % n, "through": ev,
                "judged": True, "set": {
                    "title": "Three", "status": status, "level": "task",
                    "close_results": results}}) + "\n"
        a, b = ({"ev": "01J8X0M2QQ4T7N0B6V5C3D2" + n, "kind": "task",
                 "rev": NEW, "why": "ok", "against": []}
                for n in ("0AF", "E2G"))
        rows = [snapshot(1, "done", [a]), snapshot(2, "cancelled", []),
                snapshot(3, "done", [b, a])]
        paths = [os.path.join(self.dir, ".work", n + ".jsonl")
                 for n in ("todo", "done", "archive")]
        for cut in range(4):
            with self.subTest(archived=cut):
                self.write_log("".join(rows[cut:]), "done")
                self.write_log("".join(rows[:cut]), "archive")
                want = fold.fold(paths).items["I"]["close_results"]
                self.assertEqual([r.get("undone") for r in want], [None, True])
                for _ in range(2):
                    self.wl("add", "Something to compact")
                    self.wl("compact", "--yes")
                    self.assertEqual(
                        fold.fold(paths).items["I"]["close_results"], want)

    def test_a_snapshot_that_merges_after_a_compaction_reads_the_same(self):
        """The middle one was canceled, and undoes the close in the first."""
        def snapshot(n, status, results):
            ev = "01J8X0M2QQ4T7N0B6V5C3D2E%dF" % n
            return json.dumps({
                "ev": ev, "item": "I", "op": "snapshot", "actor": "a",
                "ts": "2025-01-0%dT00:00:00Z" % n, "through": ev,
                "judged": True, "set": {
                    "title": "Late", "status": status, "level": "task",
                    "close_results": results}}) + "\n"
        c = {"ev": "01J8X0M2QQ4T7N0B6V5C3D20AF", "kind": "task", "rev": NEW,
             "why": "ok", "against": []}
        first, middle, last = (snapshot(1, "done", [c]),
                               snapshot(2, "cancelled", []),
                               snapshot(3, "done", [c]))
        got = []
        for early in (first, ""):
            self.write_log("", "done")
            self.write_log(early + middle + last, "archive")
            self.wl("add", "Something to compact")
            self.wl("compact", "--yes")
            if not early:
                with open(os.path.join(self.dir, ".work", "archive.jsonl"),
                          "a", encoding="utf-8") as fh:
                    fh.write(first)
            got.append(self.audit("--first", "1", code=3))
        self.assertEqual(*got)

    def test_snapshots_read_the_same_whichever_merges_after_a_compaction(self):
        """Every choice of three snapshots that a compaction saw, with the
        others merged after it, for a middle one that was not done."""
        def close(n, against=()):
            return {"ev": "01J8X0M2QQ4T7N0B6V5C3D2%dAF" % n, "kind": "task",
                    "rev": NEW, "why": "ok", "against": list(against)}

        def snapshot(n, status, results):
            ev = "01J8X0M2QQ4T7N0B6V5C3D2%dXF" % n
            return {"ev": ev, "item": "I", "op": "snapshot", "actor": "a",
                    "ts": "2025-01-0%dT00:00:00Z" % n, "through": ev,
                    "judged": True, "set": {
                        "title": "Late", "status": status, "level": "task",
                        "close_results": results}}
        paths = [os.path.join(self.dir, ".work", name + ".jsonl")
                 for name in ("todo", "done", "archive")]

        def report(steps, where):
            """The rows of each step merge after a compaction of the last."""
            for path in paths:
                open(path, "w", encoding="utf-8").close()
            for n, rows in enumerate(steps):
                if n:
                    compact.compact(*paths)
                    # An open item is never in the archive.
                    where = 2 if all(row["set"]["status"] in fold.CLOSED_STATUSES
                                     for row in rows) else 0
                path = paths[where]
                with open(path, "a", encoding="utf-8") as fh:
                    fh.writelines(json.dumps(row) + "\n" for row in rows)
            return close_audit.run_audit(paths, target=1)
        for against in ((), ("no verdict",)):
            c, d = close(1, against), close(3)
            for middle in ("cancelled", "todo", "blocked"):
                for last in ([c], [d], [c, d]):
                    rows = [snapshot(1, "done", [c]),
                            snapshot(2, middle, []),
                            snapshot(3, "done", last)]
                    self.compare_splits(rows, report, (
                        close_audit.FAILED if against
                        else close_audit.NOT_FINISHED if last == [c]
                        else close_audit.PASSED))

    def compare_splits(self, rows, report, code):
        """`rows` give one report with `code`, whichever of them each of two
        compactions saw, and in whichever log. In todo.jsonl it folds them
        into one."""
        want = report([rows], 2)
        self.assertEqual(want[1], code, want)
        for split in itertools.product(range(3), repeat=len(rows)):
            steps = [[row for row, at in zip(rows, split) if at == step]
                     for step in range(3)]
            for where in range(3):
                with self.subTest(rows=rows, split=split, where=where):
                    self.assertEqual(report(steps, where), want)

    def test_only_a_checkpoint_that_blocks_the_item_undoes_its_close(self):
        """Seen by a snapshot with no `through`, because a snapshot with one
        replaces every event before it."""
        c = {"ev": "01J8X0M2QQ4T7N0B6V5C3D20AF", "kind": "task", "rev": NEW,
             "why": "ok", "against": []}
        done = {"title": "T", "status": "done", "close_results": [c]}
        for kind, undone in (("blocker", True), ("action", None)):
            rows = [{"ev": "01J8X0M2QQ4T7N0B6V5C3D2%dXF" % n, "item": "I",
                     "actor": "a", "ts": "2025-01-0%dT00:00:00Z" % n, **more}
                    for n, more in enumerate((
                        {"op": "create", "set": dict(done, close_results=[])},
                        {"op": "checkpoint", "set": {
                            "next": {"type": kind, "text": "x"}}},
                        {"op": "snapshot", "judged": True, "set": done}), 1)]
            with self.subTest(kind=kind):
                got = fold.fold_events(rows).items["I"]["close_results"]
                self.assertEqual([r.get("undone") for r in got if r["ev"]
                                  == c["ev"]], [undone])

    def test_an_event_cannot_change_the_recorded_results(self):
        item = self.task(evidence=(NEW, "fail"))
        self.wl("close", item, "--force")
        log, want = self.log(), self.audit("--first", "1", code=1)
        other = {"ev": "01J8X0M2QQ4T7N0B6V5C3D20AF", "kind": "task",
                 "rev": NEW, "why": "ok", "against": []}
        for change in ({"set": {"close_results": None}},
                       {"set": {"close_results": [], "title": "Good"}},
                       {"set": {"close_results": "x"}},
                       {"add": {"close_results": [other]}},
                       {"del": {"close_results": json.loads(self.wl(
                           "show", item))["close_results"]}}):
            with self.subTest(change=change):
                self.write_log(log + json.dumps(dict({
                    "ev": "7" + "0" * 25, "item": item, "op": "update",
                    "actor": "a", "ts": "2026-12-22T20:00:00Z"}, **change))
                    + "\n")
                self.assertEqual(self.audit("--first", "1", code=1), want)
        # The rest of such an event still applies.
        self.write_log(log + json.dumps({
            "ev": "7" + "0" * 25, "item": item, "op": "update", "actor": "a",
            "ts": "2026-12-22T20:00:00Z",
            "set": {"close_results": [], "title": "Renamed"}}) + "\n")
        self.assertEqual(self.audit("--first", "1", code=1),
                         want.replace("Good", "Renamed"))
        self.write_log("".join(json.dumps(dict(row, set=dict(
            row["set"], close_results=None))) + "\n" if n == 0
            else json.dumps(row) + "\n" for n, row in enumerate(
                map(json.loads, log.splitlines()))))
        self.assertEqual(self.audit("--first", "1", code=1), want)

    def test_a_result_of_another_close_does_not_judge_this_one(self):
        other = {"ev": "01J8X0M2QQ4T7N0B6V5C3D20AF", "kind": "task",
                 "rev": NEW, "why": "ok", "against": []}
        rows = [{"ev": "01J8X0M2QQ4T7N0B6V5C3D21AF", "op": "create",
                 "set": {"title": "T", "status": "todo"}},
                {"ev": "01J8X0M2QQ4T7N0B6V5C3D22AF", "op": "update",
                 "set": {"status": "done"}, "add": {"close_results": [other]}}]
        rows = [dict(row, item="I", actor="a", ts="2026-12-22T20:00:00Z")
                for row in rows]
        got = fold.fold_events(rows).items["I"]["close_results"]
        self.assertEqual([(r["ev"], r["kind"]) for r in got],
                         [(rows[1]["ev"], fold.UNRECORDED)])
        own = dict(other, ev=rows[1]["ev"])
        rows[1]["add"] = {"close_results": [other, own]}
        self.assertEqual(
            fold.fold_events(rows).items["I"]["close_results"], [own])

    def test_only_an_event_that_sets_the_item_done_adds_a_result(self):
        """Its own result, on every kind of event."""
        first, second = ("01J8X0M2QQ4T7N0B6V5C3D2%dAF" % n for n in (1, 2))
        for op, sets, kept in (
                ("close", {"status": "done"}, True),
                ("update", {"status": "done"}, True),
                ("close", {"status": "cancelled"}, False),
                ("close", {}, False),
                ("update", {"title": "Renamed"}, False),
                ("update", {"status": "in_progress"}, False),
                ("reopen", {"status": "done"}, False),
                ("create", {"title": "T", "status": "done"}, False),
                ("reopen", {}, False), ("link", {}, False),
                ("checkpoint", {"next": {"type": "action"}}, False),
                ("create", {"title": "T", "status": "todo"}, False)):
            for known in (True, False):
                rows = [{"ev": first, "op": "create",
                         "set": {"title": "T", "status": "todo"}}][:known]
                own = {"ev": second, "kind": "task", "rev": NEW, "why": "ok",
                       "against": []}
                for added in ([own], own):
                    event = {"ev": second, "op": op, "set": sets,
                             "add": {"close_results": added}}
                    got = fold.fold_events([dict(
                        row, item="I", actor="a", ts="2026-12-22T20:00:00Z")
                        for row in rows + [event]]).items["I"]
                    with self.subTest(op=op, sets=sets, known=known):
                        self.assertEqual(own in got.get("close_results", []),
                                         kept)

    def test_an_update_held_as_a_conflict_adds_no_result(self):
        """Two branches set the status from one earlier write. The item keeps
        the status it had, so neither of them closed it."""
        ids = ["01J8X0M2QQ4T7N0B6V5C3D2%dAF" % n for n in (1, 2, 3)]
        own = {"ev": ids[2], "kind": "task", "rev": NEW, "why": "ok",
               "against": []}
        for before in ("todo", "done"):
            item = fold.fold_events([dict(
                row, item="I", actor="a", ts="2026-12-22T20:00:00Z") for row in (
                    {"ev": ids[0], "op": "create",
                     "set": {"title": "T", "status": before}},
                    {"ev": ids[1], "op": "update", "base": {"status": ids[0]},
                     "set": {"status": "blocked"}},
                    {"ev": ids[2], "op": "update", "base": {"status": ids[0]},
                     "set": {"status": "done"},
                     "add": {"close_results": [own]}})]).items["I"]
            with self.subTest(before=before):
                self.assertEqual(len(item["_conflicts"]), 1)
                self.assertEqual(item["status"], before)
                self.assertNotIn(own, item.get("close_results", []))

    def test_a_close_that_an_older_merge_rescue_wrote_again_keeps_its_result(
            self):
        """It has a new id, and its result the first one."""
        item = self.task(evidence=(NEW, "fail"))
        self.wl("close", item, "--force")
        want = self.audit("--first", "1", code=1)
        rows = [json.loads(line) for line in self.log().splitlines()]
        rows[-1].update(rescued_from=rows[-1]["ev"],
                        ev=rows[-1]["ev"][:-1] + "Z")
        self.write_log("".join(json.dumps(row) + "\n" for row in rows))
        self.assertEqual(self.audit("--first", "1", code=1), want)
        again = compact._reissue(rows[-1], 1790000000000)
        self.assertEqual(again["add"]["close_results"][0]["ev"], again["ev"])

    def test_pruning_changes_nothing_that_merges_later(self):
        """The archive holds snapshots of a done item, written in any order.
        Whatever a branch then brings, before, between or after the places
        where they apply, reads the same with and without a compaction."""
        paths = [os.path.join(self.dir, ".work", name + ".jsonl")
                 for name in ("todo", "done", "archive")]

        def at(n):
            return "01J8X0M2QQ4T7N0B6V5C3D2%dAF" % n

        def result(n, against=()):
            return {"ev": at(n), "kind": "task", "rev": NEW, "why": "ok",
                    "against": list(against)}

        def event(n, op, **more):
            return dict({"ev": at(n), "item": "I", "op": op, "actor": "a",
                         "ts": "2025-01-01T00:00:00Z"}, **more)

        def snapshot(place, written, results=(result(1),), **more):
            through = {} if place is None else {"through": at(place)}
            return dict(event(0, "snapshot", judged=True, set={
                "title": "T", "status": "done",
                "close_results": list(results)}),
                ev="01J9X0M2QQ4T7N0B6V5C3D2%dAF" % written, **through, **more)

        def read(rows, late, compacted):
            for path in paths:
                open(path, "w", encoding="utf-8").close()
            self.write_log("".join(json.dumps(r) + "\n" for r in rows),
                           "archive")
            if compacted:
                self.assertTrue(compact.compact(*paths))
            self.write_log(self.log() + json.dumps(late) + "\n")
            return fold.fold(paths).items, close_audit.run_audit(paths, target=1)
        late = []
        for n in (3, 5, 7):
            late += [
                event(n, "close", set={"status": "done"}, add={
                    "close_results": [result(n, ["no verdict"])]}),
                event(n, "close", set={"status": "done"}),
                event(n, "close", set={"status": "cancelled"}),
                event(n, "reopen"),
                event(n, "update", set={"title": "Renamed"}),
                dict(snapshot(n, 9), set={"title": "T",
                                          "status": "cancelled"})]
        mark = {"ev": at(8), "op": "compact", "actor": "a", "through": at(8),
                "ts": "2025-01-01T00:00:00Z"}
        for places in ((2, 4), (4, 2), (2, 6), (6, 2), (2, 4, 6), (6, 4, 2),
                       (4, 6, 2), (2, None), (None, 6), (4, 4)):
            for last in ({}, {"not_done_at": at(0)}, {"not_done_at": at(3)},
                         {"results": ()}, {"results": (result(1), result(2))}):
                rows = [snapshot(place, n, **(last if n == 1 else {}))
                        for n, place in enumerate(places, 1)] + [mark]
                for row in late:
                    with self.subTest(places=places, last=last, late=row):
                        self.assertEqual(read(rows, row, True),
                                         read(rows, row, False))

    def test_updates_based_on_two_equal_snapshots_still_disagree(self):
        """Two branches that each compacted leave two equal snapshots of a done
        item. A change of its status that names one of them, and another that
        names the other, stay a conflict after the next compaction. The merge
        check stops the one case where they would not."""
        paths = [os.path.join(self.dir, ".work", name + ".jsonl")
                 for name in ("todo", "done", "archive")]
        ids = ["01J8X0M2QQ4T7N0B6V5C3D2%dAF" % n for n in range(1, 6)]
        close = {"ev": ids[0], "kind": "task", "rev": NEW, "why": "ok",
                 "against": []}

        def event(n, op, sets, **more):
            return dict({"ev": ids[n], "item": "I", "op": op, "actor": "a%d" % n,
                         "ts": "2025-01-01T00:00:00Z", "set": sets}, **more)
        equal = [event(n, "snapshot", {"title": "T", "status": "done",
                                       "close_results": [close]},
                       judged=True, through=ids[0]) for n in (1, 2)]

        def read(updates, first):
            """`first`: how many of `updates` merge before the compaction. None:
            there is no compaction."""
            self.write_log("".join(json.dumps(r) + "\n" for r in equal),
                           "archive")
            self.write_log("".join(json.dumps(r) + "\n"
                                   for r in updates[:first]), "done")
            self.write_log("")
            if first is not None:
                self.wl("add", "Something to compact")
                self.wl("compact", "--yes")
                with open(paths[1], "a", encoding="utf-8") as fh:
                    fh.writelines(json.dumps(r) + "\n" for r in updates[first:])
            item = fold.fold(paths).items["I"]
            return ({k: v for k, v in item.items() if not k.startswith("_h")},
                    close_audit.run_audit(paths, target=1))
        for field, values in (("status", ("cancelled", "blocked")),
                              ("title", ("One", "Two"))):
            updates = [event(n + 3, "update", {field: value},
                             base={field: ids[n + 1]})
                       for n, value in enumerate(values)]
            want = read(updates, None)
            self.assertEqual(len(want[0]["_conflicts"]), 1)
            for order, first in itertools.product(
                    (updates, updates[::-1]), range(3)):
                with self.subTest(field=field, first=first,
                                  order=[u["set"] for u in order]):
                    got = read(order, first)
                    check = subprocess.run(
                        [sys.executable, compact.__file__,
                         "--merge-check", *paths[:2]], capture_output=True)
                    # The later update opened the item, and a compaction folded
                    # it. The earlier one is then late, as any change is.
                    late = first == 1 and order[0]["set"] == {
                        "status": "blocked"}
                    self.assertEqual(check.returncode, int(late))
                    if not late:
                        self.assertEqual(got, want)

    def test_a_mark_has_the_time_of_the_snapshot_that_shows_it(self):
        """Not an earlier one: an audit that starts between the two would
        then pass over an item that is done with no result."""
        def at(n):
            return ulid.encode(1790000000000 + n * 1000, b"\0" * 10)

        def snapshot(item, n, status, results):
            return {"ev": at(n), "item": item, "op": "snapshot", "actor": "a",
                    "ts": "2026-09-21T00:00:00Z", "through": at(n),
                    "judged": True, "set": {"title": item, "status": status,
                                            "close_results": results}}
        old, good = ({"ev": at(n), "kind": "task", "rev": NEW, "why": "ok",
                      "against": []} for n in (10, 26))
        self.write_log("".join(json.dumps(row) + "\n" for row in (
            snapshot("I", 11, "done", [old]),
            snapshot("I", 21, "cancelled", []),
            snapshot("I", 31, "done", [old]),
            snapshot("J", 27, "done", [good]))), "archive")
        self.write_log("")
        for _ in range(2):
            for start in (22, 25, 30):
                since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(
                    1790000000 + start))
                self.assertIn("No result to judge:\n  I  I: ", self.audit(
                    "--first", "1", "--since", since, code=3))
            self.wl("add", "Something to compact")
            self.wl("compact", "--yes")

    def test_a_rescue_does_not_repair_a_result(self):
        """One with no id cannot be read, and stays so under a new id."""
        for bad in ({}, {"ev": None}, {"ev": 7}):
            result = dict({"kind": "task", "rev": NEW, "why": "ok",
                           "against": []}, **bad)
            event = {"ev": "01J8X0M2QQ4T7N0B6V5C3D22AF", "item": "I",
                     "op": "close", "actor": "a", "set": {"status": "done"},
                     "add": {"close_results": [result]}}
            self.assertEqual(compact._reissue(event, 1790000000000)["add"],
                             event["add"])

    def test_a_not_done_at_that_is_not_text_does_not_stop_a_compaction(self):
        paths = [os.path.join(self.dir, ".work", name + ".jsonl")
                 for name in ("todo", "done", "archive")]
        for value in (None, 7, 0, [], {}):
            with self.subTest(value=value):
                for path in paths[:2]:
                    open(path, "w", encoding="utf-8").close()
                self.write_log("".join(json.dumps({
                    "ev": "01J8X0M2QQ4T7N0B6V5C3D2%dXF" % n, "item": "I",
                    "op": "snapshot", "actor": "a", "judged": True,
                    "ts": "2025-01-0%dT00:00:00Z" % n, "not_done_at": value,
                    "set": {"title": "T", "status": "done"}}) + "\n"
                    for n in (1, 2)), "archive")
                want = fold.fold(paths).items
                self.assertTrue(compact.compact(*paths))
                self.assertEqual(fold.fold(paths).items, want)

    def test_a_result_that_cannot_be_read_stops_a_pass(self):
        item = self.task()
        self.wl("close", item)
        log = self.log()
        ev = json.loads(log.splitlines()[-1])["ev"]
        for value in (False, 0, "", {}):
            rows = [json.loads(line) for line in log.splitlines()]
            rows[0]["set"]["close_results"] = value
            self.write_log("".join(json.dumps(row) + "\n" for row in rows))
            self.audit("--first", "1")      # not from a create
            rows[0].update(op="snapshot", judged=True)
            self.write_log("".join(json.dumps(row) + "\n" for row in rows))
            self.assertIn(": close result ",
                          self.audit("--first", "1", code=2))
        for bad in ("x", {"ev": ev}, {"ev": ev, "kind": "task", "rev": 7,
                                      "against": ["no verdict"]},
                    {"ev": ev, "kind": "none", "against": [], "why": 7},
                    {"ev": 12345678901234567890123456, "kind": "unrecorded"},
                    {"ev": [ev], "kind": "unrecorded"},
                    {"ev": ev, "kind": "unrecorded", "against": 7},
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
                self.wl("compact", "--yes")
                self.assertEqual(self.run_wl("audit").returncode, 2)
                self.write_log("", "done")
        rows = [json.loads(line) for line in log.splitlines()]
        rows[-1]["set"]["close_results"] = "text"
        del rows[-1]["add"]
        self.write_log("".join(json.dumps(row) + "\n" for row in rows))
        for _ in range(2):
            p = self.run_wl("audit", "--first", "1")
            self.assertEqual(p.returncode, 3, p.stdout + p.stderr)
            self.assertIn("No result to judge:\n  " + item, p.stdout)
            self.wl("compact", "--yes")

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
        self.assertLessEqual(len(json.dumps(close_audit._shorten("\u00e9" * 500))),
                             close_audit.TEXT_BYTES)

    def test_a_fixed_copy_of_real_logs(self):
        """Lines copied from this repository's two logs on 2026-12-22."""
        logs = os.path.join(HERE, "fixtures", "audit_logs")
        paths = [os.path.join(logs, name + ".jsonl")
                 for name in ("todo", "done", "archive", "harness")]
        lines, code = close_audit.run_audit(paths, target=5000)
        self.assertEqual(code, close_audit.NOT_FINISHED)
        with open(os.path.join(logs, "report.txt"), encoding="utf-8") as fh:
            self.assertEqual(lines, fh.read().splitlines())
        lines, code = close_audit.run_audit(paths, "2026-12-23", target=5000)
        self.assertEqual((lines, code), ([
            "Audit of closes: 0 counted on 0 tickets, target 5000 tickets",
            "Result: not finished, 5000 more tickets needed"],
            close_audit.NOT_FINISHED))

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
                            (("--since", ""), "YYYY-MM-DD"),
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
        lines, code = close_audit.run_audit(paths, target=3)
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

    def missed_close(self, refuse=True, args=("--pull-only",)):
        """A run whose listing fails, whose pull sees the close, and whose
        `worklog close` is refused."""
        real = os.path.join(self.dir, "bin", "wiki-ticket", "worklog")
        with open(real, encoding="utf-8") as fh:
            text = fh.read()
        if refuse:
            with open(real, "w", encoding="utf-8") as fh:
                self.assertIn("def cmd_close(a):\n", text)
                fh.write(text.replace("def cmd_close(a):\n", "def cmd_close(a):\n"
                                      "    sys.exit('refused')\n", 1))
        self.fake("_fail_next_pull", "1")
        out = self.sync(*args)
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
        self.assertEqual(self.sync_state().get("unclosed"), None)
        self.assertEqual(len(self.results(self.kid)), 1)

    def test_a_waiting_close_is_dropped_when_the_ticket_is_reopened(self):
        self.sync()
        key = self.show(self.kid)["external"]["key"]
        self.close_ticket()
        self.missed_close()
        self.edit_tickets(lambda tickets: tickets[key].update(closed=False))
        self.missed_close(False)
        self.assertEqual(self.sync_state().get("unclosed"), None)
        self.assertEqual(self.show(self.kid)["status"], "todo")

    def test_a_waiting_close_stays_for_a_status_that_is_not_open(self):
        self.sync()
        key = self.show(self.kid)["external"]["key"]
        self.close_ticket()
        self.missed_close()
        self.edit_tickets(lambda tickets: (
            tickets[key].update(closed=False),
            tickets[key]["item"].update(status="cancelled")))
        self.assertIn("remote %s is now cancelled" % key,
                      self.missed_close(False, args=("--push-only",)))
        self.assertEqual(self.sync_state()["unclosed"], {self.kid: key})

    def test_a_waiting_close_whose_ticket_is_gone_waits_for_a_person(self):
        """The tracker may only be out of reach, also when it lists others."""
        self.sync()
        key = self.show(self.kid)["external"]["key"]
        self.close_ticket()
        self.missed_close()
        self.edit_tickets(lambda tickets: tickets.pop(key))
        for run in (lambda: self.missed_close(False),
                    lambda: self.sync("--push-only"), self.sync):
            self.assertIn("remote %s was not found" % key, run())
            self.assertEqual(self.sync_state()["unclosed"], {self.kid: key})
        self.wl("unlink", self.kid)
        self.assertNotIn("was not found", self.sync("--push-only"))
        self.assertEqual(self.sync_state().get("unclosed"), None)

    def test_an_empty_answer_about_one_ticket_says_it_was_not_found(self):
        self.sync()
        key = self.show(self.kid)["external"]["key"]
        self.close_ticket()
        self.missed_close()
        self.fake("_empty_get", "on")
        out = self.missed_close(False, args=("--push-only",))
        self.assertIn("remote %s was not found" % key, out)
        self.assertIn("worklog unlink " + self.kid, out)
        self.assertEqual(self.sync_state()["unclosed"], {self.kid: key})

    def test_a_waiting_close_ignores_an_answer_about_another_ticket(self):
        self.sync()
        key = self.show(self.kid)["external"]["key"]
        self.close_ticket()
        self.missed_close()
        self.wl("update", self.kid, "--title", "Edited")
        other = self.show(self.parent)["external"]["key"]
        real = os.path.join(self.dir, "bin", "wiki-ticket", "sync_dispatch.py")
        with open(real, encoding="utf-8") as fh:
            text = fh.read()
        ask = '["get", key]'
        self.assertIn(ask, text)
        with open(real, "w", encoding="utf-8") as fh:
            fh.write(text.replace(ask, '["get", "%s"]' % other))
        self.assertIn("could not read remote %s" % key,
                      self.missed_close(False, args=("--push-only",)))
        self.assertEqual(self.sync_state()["unclosed"], {self.kid: key})

    def test_a_waiting_close_is_dropped_when_the_link_changes(self):
        self.sync()
        self.close_ticket()
        self.missed_close()
        self.wl("unlink", self.kid)
        self.missed_close(False)
        self.assertEqual(self.sync_state().get("unclosed"), None)
        self.assertEqual(self.show(self.kid)["status"], "todo")

    def test_a_waiting_close_is_not_overwritten_by_a_push(self):
        """Not by a push-only run either, and not while it cannot be read."""
        self.sync()
        key = self.show(self.kid)["external"]["key"]
        self.close_ticket()
        self.missed_close()
        self.wl("update", self.kid, "--title", "Edited")
        self.missed_close(args=("--push-only",))
        with open(self.fake_state, encoding="utf-8") as fh:
            ticket = json.load(fh)["tickets"][key]
        self.assertEqual((ticket["closed"], ticket["item"]["title"]),
                         (True, "Kid"))
        self.assertEqual(self.sync_state()["unclosed"], {self.kid: key})
        self.assertIn("Edited \u2014 closed locally", self.sync("--push-only"))
        self.assertEqual(self.sync_state().get("unclosed"), None)

    def test_a_canceled_item_stays_canceled_and_the_report_says_so(self):
        self.sync()
        self.wl("close", self.kid, "--status", "cancelled")
        self.close_ticket()
        self.assertIn("is done, and the item stays cancelled",
                      self.sync("--pull-only"))


class EveryOrder(unittest.TestCase):
    """Two branches write two events each, after a close they share. Every
    choice of events and every order they can merge in is folded. Three rules
    must hold, whatever the order:

    1. The report is the same with and without a compaction, also when it ran
       halfway through.
    2. A close that no result judges never leaves a pass. That is worked out
       here from the events alone.
    3. A parent whose subtask differs from what a sponsor approved never
       passes."""

    OPS = ("close", "old close", "reopen", "cancel", "change")
    START = 1790000000000

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="worklog-orders-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)

    def path(self, name):
        return os.path.join(self.dir, name + ".jsonl")

    def write(self, name, events):
        with open(self.path(name), "w", encoding="utf-8") as fh:
            fh.writelines(json.dumps(e) + "\n" for e in events)

    def fold(self, events):
        self.write("branch", events)
        return fold.fold([self.path("branch")]).items

    def event(self, step, item, op, **more):
        return dict({"ev": ulid.new(self.START + step * 1000), "item": item,
                     "op": op, "ts": "2026-09-21T00:00:%02dZ" % step,
                     "actor": "ada"}, **more)

    def checkpoint(self, step, item, sha):
        return self.event(step, item, "checkpoint", set={
            "revision": {"sha": sha}, "recorded_by": "ada", "held_by": "ada",
            "evidence": [{"check": "pytest", "result": "pass",
                          "revision": sha}],
            "verdicts": [{"kind": "verdict", "result": "pass", "by": "bea",
                          "recorded_by": "ada", "revision": sha}]})

    def act(self, op, step, seen, ids, parent):
        """The event `op` writes on a branch that has seen `seen`."""
        target, kid = ids
        if op == "change":
            return self.checkpoint(step, kid if parent else target, OLD)
        if op == "reopen":
            return self.event(step, target, "reopen")
        if op == "cancel":
            return self.event(step, target, "close",
                              set={"status": "cancelled"})
        event = self.event(step, target, "close", set={"status": "done"})
        items = self.fold(seen)
        if parent:
            event["set"]["close_approval"] = {
                "by": "rick", "at": event["ts"], "strict": True,
                "digest": readiness.subtask_digest(items, target, True)}
        return event if op == "old close" else close_audit.record_result(
            items, items[target], event)

    def scenario(self, number, ops, order, parent):
        """(the item, the merged events, each branch's events) of one choice
        and one order."""
        target, kid = (ulid.encode(self.START, bytes([n]) + b"\0" * 5
                                   + number.to_bytes(4, "big"))
                       for n in (1, 2))
        base = [self.event(0, target, "create", set={
            "title": "T", "status": "todo", "level": "story", "owner": "ada",
            "acceptance_criteria": "It runs"})]
        if parent:
            base += [self.event(0, kid, "create", set={
                "title": "K", "status": "done", "level": "task",
                "owner": "ada", "parent": target})]
        base.append(self.checkpoint(1, kid if parent else target, NEW))
        base.append(self.act("close", 2, base, (target, kid), parent))
        branches, merged = {"x": list(base), "y": list(base)}, list(base)
        todo = {"x": list(ops[:2]), "y": list(ops[2:])}
        for step, name in enumerate(order, 3):
            event = self.act(todo[name].pop(0), step, branches[name],
                             (target, kid), parent)
            branches[name].append(event)
            merged.append(event)
        return target, merged, branches

    @staticmethod
    def unjudged(target, events):
        """True when a stretch of `done` has no result, or a close by an
        older worklog is in it."""
        judged = None       # None: not done. Else: a result was recorded.
        for event in events:
            if event["item"] != target or event["op"] not in ("close",
                                                              "reopen"):
                continue
            if (event.get("set") or {}).get("status") != "done":
                if judged is False:
                    return True
                judged = None
            elif "add" in event:
                judged = True
            elif "again" not in event:
                return True
            else:
                judged = bool(judged)
        return judged is False

    def report(self, paths):
        """item -> what the audit says about it, over every item of a log."""
        items = fold.fold(paths).items
        out = {}
        for item, result, why in close_audit.every_close(items):
            out.setdefault(item["id"], []).append(
                (result["ev"], result["kind"], bool(result.get("undone")),
                 tuple(why)))
        return out, items

    def check(self, batch, cut):
        """`batch`: [(target, events, parent)]. `cut`: how many events of
        each scenario a compaction saw."""
        for name in ("todo", "done", "archive"):
            if os.path.exists(self.path(name)):
                os.remove(self.path(name))
        everything = [e for _t, events, _p in batch for e in events]
        self.write("full", everything)
        want, _items = self.report([self.path("full")])
        size = max(len(events) for _t, events, _p in batch)
        self.write("todo", [e for _t, events, _p in batch
                            for e in events[:len(events) - size + cut]])
        compact.compact(self.path("todo"), self.path("done"))
        with open(self.path("todo"), "a", encoding="utf-8") as fh:
            fh.writelines(json.dumps(e) + "\n" for _t, events, _p in batch
                          for e in events[len(events) - size + cut:])
        got, items = self.report([self.path(n) for n in
                                  ("todo", "done", "archive")])
        self.assertEqual(got, want)
        for target, events, parent in batch:
            says = got[target]
            what = [(e["op"], e.get("set", {}).get("status"), "add" in e,
                     "again" in e) for e in events[2:]]
            if self.unjudged(target, events):
                self.assertIn(fold.UNRECORDED, [kind for _e, kind, _u, _w
                                                in says], what)
            if parent:
                now = readiness.subtask_digest(items, target, True)
                for result in items[target]["close_results"]:
                    if result.get("digest") not in (None, now):
                        why = [w for ev, _k, _u, w in says
                               if ev == result["ev"]]
                        self.assertTrue(why and all(why), what)

    def compacted(self, name, events, older=False, hidden=()):
        """The lines a branch leaves after its own compaction. An older
        worklog keeps the results it finds, and knows no marks. The items in
        `hidden` had only closes that it did not judge."""
        self.write(name + "-todo", events)
        done = self.path(name + "-done")
        if os.path.exists(done):
            os.remove(done)
        compact.compact(self.path(name + "-todo"), done, self.path("none"))
        lines = []
        for path in (self.path(name + "-todo"), done):
            if os.path.exists(path):
                with open(path, encoding="utf-8") as fh:
                    lines += fh.read().splitlines()
        if not older:
            return lines
        out = []
        for event in map(json.loads, lines):
            event.pop("judged", None)
            sets = event.get("set") or {}
            if "close_results" in sets:
                sets["close_results"] = [
                    {k: v for k, v in r.items() if k != "undone"}
                    for r in sets["close_results"]
                    if r["kind"] != fold.UNRECORDED]
                if event["item"] in hidden:
                    del sets["close_results"]
            out.append(json.dumps(event))
        return out

    def check_two_compactions(self, batch, older=""):
        """Each branch compacts by itself, and then they merge. No failure,
        no missing result, and no `undone` that either branch knew is lost.
        `older` names the branches that an older worklog compacted: of those
        the results they recorded are kept, and each snapshot leaves its own
        mark, open or done. When both are older, half of the items have no
        result at all, and only the marks can tell."""
        known, lines = [], []
        hidden = {row[0] for n, row in enumerate(batch)
                  if older == "xy" and (n + n // 6) % 2}
        marks = set()
        for name in "xy":
            events = [e for _t, _m, branches, _p in batch
                      for e in branches[name]]
            self.write("branch", events)
            known.append(self.report([self.path("branch")])[0])
            mine = self.compacted(name, events, name in older, hidden)
            lines += mine
            if name in older:
                marks |= {(e["item"], fold.position(e)[0])
                          for e in map(json.loads, mine)
                          if e["op"] == "snapshot"}
        for name in ("todo", "done", "archive"):
            if os.path.exists(self.path(name)):
                os.remove(self.path(name))
        # With both older, the merge meets in the archive.
        where = "archive" if older == "xy" else "todo"
        with open(self.path(where), "w", encoding="utf-8") as fh:
            fh.write("\n".join(dict.fromkeys(lines)) + "\n")
        paths = [self.path(n) for n in ("todo", "done", "archive")]
        got, items = self.report(paths)
        for target, _merged, _branches, _parent in batch:
            says = {row[:2]: row for row in got[target]}
            for ev in [ev for item, ev in marks if item == target]:
                self.assertIn((ev, fold.UNRECORDED), says)
            if target in hidden:
                continue
            for name, branch in zip("xy", known):
                for ev, kind, undone, why in branch[target]:
                    if name in older and kind == fold.UNRECORDED:
                        continue
                    self.assertIn((ev, kind), says)
                    now = says[ev, kind]
                    if name not in older:
                        self.assertGreaterEqual(now[2], undone)
                    if readiness.CHANGED not in " ".join(why):
                        self.assertLessEqual(set(why), set(now[3]))
            if items[target]["status"] == "done":
                self.assertFalse(all(row[2] for row in got[target]))
        compact.compact(*paths)
        self.assertEqual(self.report(paths)[0], got)

    def rescue_logs(self, base, mine, theirs):
        """`merge_rescue` of a compacted `mine` and `theirs`, into todo and
        done. Returns what it did, or None when it refused."""
        logs = {"base": {"todo.jsonl": base},
                "theirs": {"todo.jsonl": theirs}, "ours": {}}
        self.compacted("x", mine)
        for log in ("todo", "done"):
            with open(self.path("x-" + log), encoding="utf-8") as fh:
                logs["ours"][log + ".jsonl"] = [json.loads(e) for e in fh]
            self.write(log, [])
        with mock.patch.multiple(
                compact, _merge_state=lambda cwd: ("base", "ours", "theirs"),
                _events_at=lambda cwd, rev, path: logs[rev].get(
                    os.path.basename(path), [])), \
                contextlib.redirect_stderr(io.StringIO()) as said:
            try:
                return compact.merge_rescue(self.path("todo"),
                                            self.path("done"))[0]
            except SystemExit:
                self.assertIn("would reorder", said.getvalue())
                for log in ("todo", "done"):
                    self.assertEqual(os.path.getsize(self.path(log)), 0)
                return None

    def rescue(self, batch):
        """Branch "x" compacted, "y" did not, and `merge_rescue` joins them.
        Returns what it did as (old id, new id, item, op), or None when it
        refused, which leaves the logs as they were.

        No result that either branch knew is lost: not a failure, not a close
        with no result, and not that a close was undone."""
        events, known = {}, {}
        for name in "xy":
            events[name] = [e for _t, _m, branches, _p in batch
                            for e in branches[name]]
            self.write("branch", events[name])
            known[name] = self.report([self.path("branch")])[0]
        rescued = self.rescue_logs([e for _t, merged, _b, _p in batch
                                    for e in merged[:-4]],
                                   events["x"], events["y"])
        if rescued is None:
            return None
        paths = [self.path(n) for n in ("todo", "done")]
        self.assertEqual(compact.check_resurrection(*paths), [])
        got, items = self.report(paths)
        for target, _merged, branches, _parent in batch:
            what = [[(e["op"], e.get("set", {}).get("status"), "add" in e)
                     for e in branches[name][-2:]] for name in "xy"]
            says = {row[:2]: row for row in got[target]}
            for name in "xy":
                for ev, kind, undone, why in known[name][target]:
                    self.assertIn((ev, kind), says, what)
                    now = says[ev, kind]
                    self.assertGreaterEqual(now[2], undone, what)
                    if readiness.CHANGED not in " ".join(why):
                        self.assertLessEqual(set(why), set(now[3]), what)
            if items[target]["status"] == "done":
                self.assertFalse(all(row[2] for row in got[target]), what)
        return rescued

    def rescue_every_order(self, parent):
        """Every scenario that merge-rescue can repair. Where "y" wrote
        nothing older than what "x" folded for that item, they are repaired
        together. Where "x" closed the item and "y" changed it, each has its
        own merge, because one refusal stops a whole merge. Every other one is
        refused: a sample shows it. Returns (repaired, held)."""
        together, late, older = [], [], []
        for row in self.scenarios(parent):
            target, _merged, branches, _parent = row
            mine, theirs = ([e for e in branches[name]
                             if e["item"] == target] for name in "xy")
            new = [e for e in theirs if e not in mine]
            closed = self.fold(branches["x"])[target]["status"] != "todo"
            if closed and any(e["op"] == "checkpoint" for e in new):
                late.append(row)
            elif new and new[0]["ev"] < mine[-1]["ev"]:
                older.append(row)
            else:
                together.append(row)
        for start in range(0, len(together), 250):
            for _o, _n, item, op in self.rescue(together[start:start + 250]):
                # The subtask of a parent is done from the start.
                self.assertEqual((parent, op), (True, "held: checkpoint"))
                self.assertNotIn(item, [row[0] for row in together])
        for row in older[::25]:
            self.assertIsNone(self.rescue([row]))
        held = [did for did in map(self.rescue, ([row] for row in late)) if did]
        for did in held:
            self.assertEqual({op for _o, _n, _i, op in did},
                             {"held: checkpoint"})
        return len(together), len(held)

    def test_a_close_with_a_new_id_keeps_its_result(self):
        """An item that "y" created and closed: every event gets a new id,
        and its result goes with it."""
        for sha, verdict in ((NEW, "pass"), (OLD, "fail")):
            target, merged, branches, _p = self.scenario(
                1, ("change",) * 4, "xxyy", False) + (False,)
            mine = merged[:3]
            mine[1]["set"]["verdicts"][0]["result"] = verdict
            items = self.fold(mine[:2])
            mine[2] = close_audit.record_result(items, items[target], dict(
                mine[2], add={}))
            other = self.event(9, "01M3250V000000000000000000", "create",
                               set={"title": "O", "status": "todo"})
            with self.subTest(verdict=verdict):
                self.write("branch", mine)
                (want,) = self.report([self.path("branch")])[0][target]
                did = self.rescue_logs([], [other], mine)
                self.assertEqual(len(did), 3)
                (got,) = self.report([self.path("todo"),
                                      self.path("done")])[0][target]
                self.assertEqual(got, (did[-1][1],) + want[1:])

    def test_every_order_of_a_task_through_merge_rescue(self):
        together, held = self.rescue_every_order(False)
        self.assertGreater(together, 400)
        self.assertGreater(held, 50)

    def test_every_order_of_a_parent_through_merge_rescue(self):
        together, _held = self.rescue_every_order(True)
        self.assertGreater(together, 400)

    def test_every_order_of_two_branches_on_a_task(self):
        self.every_order(False)

    def test_every_order_of_two_branches_on_a_parent(self):
        self.every_order(True)

    def scenarios(self, parent):
        orders = sorted(set(itertools.permutations("xxyy")))
        batch = []
        for ops in itertools.product(self.OPS, repeat=4):
            for order in orders:
                batch.append(self.scenario(
                    len(batch), ops, order, parent) + (parent,))
        self.assertEqual(len(batch), 5 ** 4 * 6)
        return batch

    def every_order(self, parent):
        batch = self.scenarios(parent)
        for start in range(0, len(batch), 250):
            part = batch[start:start + 250]
            merged = [(target, events, parent)
                      for target, events, _b, parent in part]
            size = max(len(events) for _t, events, _p in merged)
            for cut in (size, size - 2):
                self.check(merged, cut)
            # "x" would repeat "y": every choice and order is here both ways.
            for older in ("", "y", "xy"):
                self.check_two_compactions(part, older)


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
        lines, code = close_audit.run_audit([ws.log(ws.coord)], target=1)
        self.assertEqual(code, close_audit.FAILED)
        self.assertIn("  no verdict", lines)


if __name__ == "__main__":
    unittest.main()
