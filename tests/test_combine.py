#!/usr/bin/env python3
"""HH-S-014, HH-S-015, HH-S-016 (#17, #18, #19). Combine workers' changes.

Design: docs/harness-handoff/design/parallel-safety.md, section Combine, and
the proposed ADR docs/harness-handoff/adrs/field-level-conflict-on-fold.md
(HH-001). A field write names the write it replaced as its `base`. Two
writes of one field with the same base and different values are a
conflict: both values, both authors, both times, neither applied. The same
value twice is not a conflict. Distinct fields both survive. A worker whose
changes cannot be read stops the combine. The coordinator resolves with a
value and a reason; no reason is refused with "give a reason".
"""
import itertools
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
import fold  # noqa: E402


def run(cwd, actor, *args):
    env = dict(os.environ)
    env["WORKLOG_NO_SESSION_WARN"] = "1"
    return subprocess.run(
        [sys.executable, os.path.join(cwd, "bin", "wiki-ticket", "worklog"),
         "--actor", actor, *args],
        cwd=cwd, capture_output=True, text=True, env=env)


class Workspace(unittest.TestCase):
    """A coordinator's checkout and workers cloned from it."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="worklog-combine-")
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.coord = os.path.join(self.root, "coord")
        os.makedirs(os.path.join(self.coord, ".work"))
        shutil.copytree(os.path.join(ROOT, "bin"), os.path.join(self.coord, "bin"))
        self.item = self.ok(self.coord, "rick", "add", "Parent story",
                            "--priority", "P2")
        self.ok(self.coord, "rick", "update", self.item, "--title", "Parent")

    def ok(self, cwd, actor, *args):
        p = run(cwd, actor, *args)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return p.stdout.strip()

    def worker(self, name):
        path = os.path.join(self.root, name)
        shutil.copytree(self.coord, path)
        return path

    def log(self, where):
        return os.path.join(where, ".work", "todo.jsonl")

    def text(self, where):
        with open(self.log(where), encoding="utf-8") as fh:
            return fh.read()

    def state(self, where=None):
        r = fold.fold([self.log(where or self.coord)])
        return r, r.items[self.item]

    def combine(self, *workers):
        return run(self.coord, "rick", "combine",
                   *("%s=%s" % (n, self.log(w)) for n, w in workers))


class WritesNameTheirBase(Workspace):
    def test_an_update_names_the_write_it_replaced(self):
        lines = [json.loads(l) for l in self.text(self.coord).splitlines()]
        rename = lines[-1]
        self.assertEqual(rename["base"], {"title": lines[0]["ev"]})
        self.ok(self.coord, "rick", "update", self.item, "--title", "Again")
        last = json.loads(self.text(self.coord).splitlines()[-1])
        self.assertEqual(last["base"], {"title": rename["ev"]})

    def test_a_field_never_written_names_the_create(self):
        create = json.loads(self.text(self.coord).splitlines()[0])
        self.ok(self.coord, "rick", "update", self.item, "--body", "text")
        last = json.loads(self.text(self.coord).splitlines()[-1])
        self.assertEqual(last["base"], {"body": create["ev"]})

    def test_one_worker_editing_twice_is_not_a_conflict(self):
        self.ok(self.coord, "ada", "update", self.item, "--title", "One")
        self.ok(self.coord, "ada", "update", self.item, "--title", "Two")
        r, item = self.state()
        self.assertEqual(item["title"], "Two")
        self.assertEqual(r.conflicts(), [])


class DistinctFields(Workspace):
    """HH-T-014-1 (#65). Given worker 1 changed the parent's priority and
    worker 2 its title, combining in either order keeps both and names who
    made each."""

    def test_both_changes_are_kept_in_either_order(self):
        w1, w2 = self.worker("w1"), self.worker("w2")
        self.ok(w1, "worker-1", "update", self.item, "--priority", "P0")
        self.ok(w2, "worker-2", "update", self.item, "--title", "Renamed")
        snapshot = self.text(self.coord)
        for order in ([("worker-1", w1), ("worker-2", w2)],
                      [("worker-2", w2), ("worker-1", w1)]):
            with open(self.log(self.coord), "w", encoding="utf-8") as fh:
                fh.write(snapshot)
            p = self.combine(*order)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("priority: 'P0', by worker-1 at ", p.stdout)
            self.assertIn("title: 'Renamed', by worker-2 at ", p.stdout)
            r, item = self.state()
            self.assertEqual((item["priority"], item["title"]), ("P0", "Renamed"))
            self.assertEqual(r.conflicts(), [])

    def test_combining_twice_adds_nothing(self):
        w1 = self.worker("w1")
        self.ok(w1, "worker-1", "update", self.item, "--priority", "P0")
        self.assertEqual(self.combine(("worker-1", w1)).returncode, 0)
        before = self.text(self.coord)
        p = self.combine(("worker-1", w1))
        self.assertIn("worker-1: 0 new change(s)", p.stdout)
        self.assertEqual(self.text(self.coord), before)


class UnreadableWorker(Workspace):
    """HH-T-014-2 (#66). One worker's changes cannot be read: nothing is
    combined and that worker is named."""

    def test_a_missing_log_stops_the_combine(self):
        w1 = self.worker("w1")
        self.ok(w1, "worker-1", "update", self.item, "--priority", "P0")
        before = self.text(self.coord)
        p = run(self.coord, "rick", "combine", "worker-1=" + self.log(w1),
                "worker-2=" + os.path.join(self.root, "gone", "todo.jsonl"))
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("nothing combined: cannot read the changes of worker-2",
                      p.stderr)
        self.assertEqual(self.text(self.coord), before)

    def test_a_log_with_no_readable_line_stops_the_combine(self):
        w1 = self.worker("w1")
        bad = os.path.join(self.root, "bad.jsonl")
        with open(bad, "w", encoding="utf-8") as fh:
            fh.write("not json\n{also not\n")
        before = self.text(self.coord)
        p = run(self.coord, "rick", "combine", self.log(w1), bad)
        self.assertIn("cannot read the changes of " + bad, p.stderr)
        self.assertEqual(self.text(self.coord), before)

    def test_an_empty_log_stops_the_combine(self):
        w1 = self.worker("w1")
        self.ok(w1, "worker-1", "update", self.item, "--priority", "P0")
        empty = os.path.join(self.root, "empty.jsonl")
        with open(empty, "w", encoding="utf-8") as fh:
            fh.write("\n  \n")
        before = self.text(self.coord)
        p = run(self.coord, "rick", "combine", "worker-1=" + self.log(w1),
                "worker-2=" + empty)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("cannot read the changes of worker-2", p.stderr)
        self.assertEqual(self.text(self.coord), before)

    def test_one_corrupt_line_in_a_readable_log_is_skipped(self):
        w1 = self.worker("w1")
        self.ok(w1, "worker-1", "update", self.item, "--priority", "P0")
        with open(self.log(w1), "a", encoding="utf-8") as fh:
            fh.write("{torn\n")
        p = self.combine(("worker-1", w1))
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(self.state()[1]["priority"], "P0")


class SameField(Workspace):
    """HH-T-015-1 (#67), HH-T-015-2 (#68)."""

    def test_two_first_writes_of_a_field_are_a_conflict(self):
        w1, w2 = self.worker("w1"), self.worker("w2")
        self.ok(w1, "worker-1", "update", self.item, "--body", "One")
        self.ok(w2, "worker-2", "update", self.item, "--body", "Two")
        p = self.combine(("worker-1", w1), ("worker-2", w2))
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        r, item = self.state()
        self.assertNotIn("body", item)
        [(_, c)] = r.conflicts()
        self.assertEqual(c["field"], "body")
        self.assertEqual(sorted(v["value"] for v in c["values"]), ["One", "Two"])

    def test_a_fork_from_before_the_conflict_base_lists_that_base(self):
        wd = self.worker("wd")  # cloned before ada's rename
        self.ok(self.coord, "ada", "update", self.item, "--title", "Alpha")
        wb, wc = self.worker("wb"), self.worker("wc")
        self.ok(wb, "worker-b", "update", self.item, "--title", "Beta")
        self.ok(wc, "worker-c", "update", self.item, "--title", "Gamma")
        self.ok(wd, "worker-d", "update", self.item, "--title", "Delta")
        self.combine(("worker-b", wb), ("worker-c", wc), ("worker-d", wd))
        r, item = self.state()
        self.assertEqual(item["title"], "Parent")
        [(_, c)] = r.conflicts()
        self.assertEqual(sorted(v["value"] for v in c["values"]),
                         ["Alpha", "Beta", "Delta", "Gamma"])

    def test_one_first_write_is_applied(self):
        w1 = self.worker("w1")
        self.ok(w1, "worker-1", "update", self.item, "--body", "One")
        p = self.combine(("worker-1", w1))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        r, item = self.state()
        self.assertEqual(item["body"], "One")
        self.assertEqual(r.conflicts(), [])

    def test_the_same_first_write_twice_is_not_a_conflict(self):
        w1, w2 = self.worker("w1"), self.worker("w2")
        self.ok(w1, "worker-1", "update", self.item, "--body", "Same")
        self.ok(w2, "worker-2", "update", self.item, "--body", "Same")
        p = self.combine(("worker-1", w1), ("worker-2", w2))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        r, item = self.state()
        self.assertEqual(item["body"], "Same")
        self.assertEqual(r.conflicts(), [])

    def test_two_titles_are_a_conflict_and_neither_is_applied(self):
        w1, w2 = self.worker("w1"), self.worker("w2")
        self.ok(w1, "worker-1", "update", self.item, "--title", "Alpha")
        self.ok(w2, "worker-2", "update", self.item, "--title", "Beta")
        p = self.combine(("worker-1", w1), ("worker-2", w2))
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("title: conflict, no value applied; it stays 'Parent'",
                      p.stdout)
        self.assertIn("'Alpha', by worker-1 at ", p.stdout)
        self.assertIn("'Beta', by worker-2 at ", p.stdout)
        r, item = self.state()
        self.assertEqual(item["title"], "Parent")
        (iid, c), = r.conflicts()
        self.assertEqual(c["kind"], "combine")
        self.assertEqual(sorted((e["value"], e["by"]) for e in c["values"]),
                         [("Alpha", "worker-1"), ("Beta", "worker-2")])
        self.assertTrue(all(e["at"] for e in c["values"]))

    def test_the_same_value_twice_is_not_a_conflict(self):
        w1, w2 = self.worker("w1"), self.worker("w2")
        self.ok(w1, "worker-1", "update", self.item, "--title", "Alpha")
        self.ok(w2, "worker-2", "update", self.item, "--title", "Alpha")
        p = self.combine(("worker-1", w1), ("worker-2", w2))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        r, item = self.state()
        self.assertEqual(item["title"], "Alpha")
        self.assertEqual(r.conflicts(), [])

    def test_a_later_write_joins_the_open_conflict(self):
        w1, w2 = self.worker("w1"), self.worker("w2")
        self.ok(w1, "worker-1", "update", self.item, "--title", "Alpha")
        self.ok(w2, "worker-2", "update", self.item, "--title", "Beta")
        self.combine(("worker-1", w1), ("worker-2", w2))
        self.ok(self.coord, "ada", "update", self.item, "--title", "Gamma")
        r, item = self.state()
        self.assertEqual(item["title"], "Parent")
        (iid, c), = r.conflicts()
        self.assertEqual(sorted(e["value"] for e in c["values"]),
                         ["Alpha", "Beta", "Gamma"])

    def test_a_worker_correcting_its_own_side_replaces_it(self):
        w1, w2 = self.worker("w1"), self.worker("w2")
        self.ok(w1, "worker-1", "update", self.item, "--title", "Alpha")
        self.ok(w2, "worker-2", "update", self.item, "--title", "Beta")
        self.ok(w1, "worker-1", "update", self.item, "--title", "Alpha 2")
        self.combine(("worker-1", w1), ("worker-2", w2))
        (iid, c), = self.state()[0].conflicts()
        self.assertEqual(sorted(e["value"] for e in c["values"]),
                         ["Alpha 2", "Beta"])

    def test_writes_with_no_base_stay_last_writer_wins(self):
        log = self.log(self.coord)
        lines = [json.loads(l) for l in self.text(self.coord).splitlines()]
        rename = lines[-1]
        for n, title in ((1, "Old one"), (2, "Old two")):
            ev = dict(rename, ev="9" + rename["ev"][1:-1] + str(n),
                      set={"title": title})
            ev.pop("base", None)
            with open(log, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(ev) + "\n")
        r, item = self.state()
        self.assertEqual(item["title"], "Old two")
        self.assertEqual(r.conflicts(), [])

    def test_the_roadmap_lists_the_conflict(self):
        w1, w2 = self.worker("w1"), self.worker("w2")
        self.ok(w1, "worker-1", "update", self.item, "--title", "Alpha")
        self.ok(w2, "worker-2", "update", self.item, "--title", "Beta")
        self.combine(("worker-1", w1), ("worker-2", w2))
        self.ok(self.coord, "rick", "roadmap-render")
        with open(os.path.join(self.coord, "docs", "roadmap.md"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("`title` has parallel values, none applied: `Alpha`, `Beta`",
                      text)


class FourWorkers(Workspace):
    """The REL-002 acceptance fixture: all 24 combine orders of four
    workers, zero lost edits. Two give the parent different titles."""

    def setUp(self):
        super().setUp()
        self.ws = []
        for n, args in ((1, ("--priority", "P0")), (2, ("--title", "Alpha")),
                        (3, ("--title", "Beta")), (4, ("--body", "notes"))):
            w = self.worker("w%d" % n)
            self.ok(w, "worker-%d" % n, "update", self.item, *args)
            self.ws.append(("worker-%d" % n, w))
        self.start = self.text(self.coord)

    def check(self):
        r, item = self.state()
        self.assertEqual(item["priority"], "P0")
        self.assertEqual(item["body"], "notes")
        self.assertEqual(item["title"], "Parent")
        (iid, c), = r.conflicts()
        self.assertEqual(sorted(e["value"] for e in c["values"]), ["Alpha", "Beta"])

    def test_every_combine_order_keeps_every_edit(self):
        for order in itertools.permutations(self.ws):
            with open(self.log(self.coord), "w", encoding="utf-8") as fh:
                fh.write(self.start)
            self.combine(*order)
            self.check()

    def test_every_order_of_the_writes_in_time_keeps_every_edit(self):
        # The fold orders by event id, which is time. Re-stamp the four
        # writes in each of the 24 time orders, not only the file orders.
        writes = [json.loads(self.text(w).splitlines()[-1]) for _, w in self.ws]
        for order in itertools.permutations(range(4)):
            lines = list(self.start.splitlines())
            for slot, i in enumerate(order):
                ev = dict(writes[i])
                ev["ev"] = "9" + "0" * 24 + str(slot)  # one prefix: the slot sets the order
                lines.append(json.dumps(ev))
            with open(self.log(self.coord), "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines) + "\n")
            self.check()


class Resolve(Workspace):
    """HH-T-016-1 (#69), HH-T-016-2 (#70)."""

    def setUp(self):
        super().setUp()
        w1, w2 = self.worker("w1"), self.worker("w2")
        self.ok(w1, "worker-1", "update", self.item, "--title", "Alpha")
        self.ok(w2, "worker-2", "update", self.item, "--title", "Beta")
        self.combine(("worker-1", w1), ("worker-2", w2))

    def test_a_choice_with_a_reason_sets_the_value_and_records_who_and_why(self):
        out = self.ok(self.coord, "rick", "resolve", self.item, "--field", "title",
                      "--value", "Beta", "--reason", "matches the PRD")
        self.assertIn("title: 'Beta', chosen by rick: matches the PRD", out)
        r, item = self.state()
        self.assertEqual(item["title"], "Beta")
        self.assertEqual(r.conflicts(), [])
        (res,) = item["conflict_resolutions"]
        self.assertEqual((res["field"], res["value"], res["by"], res["reason"]),
                         ("title", "Beta", "rick", "matches the PRD"))
        self.assertEqual(sorted(e["value"] for e in res["values"]), ["Alpha", "Beta"])
        shown = json.loads(self.ok(self.coord, "rick", "show", self.item))
        self.assertEqual(shown["conflict_resolutions"][0]["reason"], "matches the PRD")

    def test_a_choice_with_no_reason_is_refused(self):
        before = self.text(self.coord)
        p = run(self.coord, "rick", "resolve", self.item, "--field", "title",
                "--value", "Beta")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("give a reason", p.stderr)
        self.assertEqual(self.text(self.coord), before)

    def test_a_blank_reason_is_refused(self):
        p = run(self.coord, "rick", "resolve", self.item, "--field", "title",
                "--value", "Beta", "--reason", "   ")
        self.assertIn("give a reason", p.stderr)

    def test_no_value_names_the_offered_values(self):
        p = run(self.coord, "rick", "resolve", self.item, "--field", "title",
                "--reason", "x")
        self.assertIn("offered: 'Alpha'; 'Beta'", p.stderr)

    def test_a_secret_in_the_reason_is_refused(self):
        p = run(self.coord, "rick", "resolve", self.item, "--field", "title",
                "--value", "Beta", "--reason",
                "token ghp_" + "a" * 36)
        self.assertIn("remove the secret", p.stderr)

    def test_an_ordinary_update_does_not_clear_the_conflict(self):
        self.ok(self.coord, "ada", "update", self.item, "--priority", "P1")
        r, item = self.state()
        self.assertEqual(len(r.conflicts()), 1)

    def test_after_the_choice_new_edits_are_ordinary(self):
        self.ok(self.coord, "rick", "resolve", self.item, "--field", "title",
                "--value", "Alpha", "--reason", "first")
        self.ok(self.coord, "ada", "update", self.item, "--title", "Later")
        r, item = self.state()
        self.assertEqual(item["title"], "Later")
        self.assertEqual(r.conflicts(), [])

    def sponsored(self):
        """A choice made by the coordinator, and a configured sponsor."""
        with open(os.path.join(self.coord, ".work", "config.yml"), "w",
                  encoding="utf-8") as fh:
            fh.write("handoff:\n  sponsors: [boss]\n")
        self.ok(self.coord, "rick", "resolve", self.item, "--field", "title",
                "--value", "Alpha", "--reason", "first")

    def override(self, who, value="Beta", reason="the PRD says so"):
        return run(self.coord, who, "resolve", self.item, "--field", "title",
                   "--value", value, "--reason", reason)

    def test_the_sponsor_may_override_the_choice(self):
        self.sponsored()
        p = self.override("Boss")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("title: 'Beta', chosen by Boss: the PRD says so", p.stdout)
        self.assertIn("This overrides 'Alpha', chosen by rick: first", p.stdout)
        _r, item = self.state()
        self.assertEqual(item["title"], "Beta")
        first, second = item["conflict_resolutions"]
        self.assertNotIn("overrides", first)
        self.assertEqual((second["by"], second["reason"]),
                         ("Boss", "the PRD says so"))
        self.assertEqual({k: second["overrides"][k] for k in ("value", "by", "at", "reason")},
                         {k: first[k] for k in ("value", "by", "at", "reason")})
        self.assertEqual(second["values"], first["values"])

    def test_an_override_can_be_overridden_and_survives_compaction(self):
        self.sponsored()
        self.assertEqual(self.override("boss").returncode, 0)
        p = run(self.coord, "rick", "compact", "--yes")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.override("boss", "Gamma", "renamed").returncode, 0)
        _r, item = self.state()
        self.assertEqual(item["title"], "Gamma")
        self.assertEqual([c["value"] for c in item["conflict_resolutions"]],
                         ["Alpha", "Beta", "Gamma"])
        self.assertEqual(item["conflict_resolutions"][1]["overrides"]["value"], "Alpha")
        self.assertEqual(item["conflict_resolutions"][2]["overrides"]["value"], "Beta")

    def test_an_override_names_the_value_it_replaces(self):
        self.sponsored()
        self.ok(self.coord, "ada", "update", self.item, "--title", "Later")
        self.assertIn("now holds 'Later'", self.override("ada").stderr)
        p = self.override("boss")
        self.assertIn("This overrides 'Alpha', chosen by rick: first", p.stdout)
        self.assertIn("It replaces 'Later'", p.stdout)
        res = self.state()[1]["conflict_resolutions"][-1]
        self.assertEqual((res["overrides"]["value"], res["overrides"]["current"]),
                         ("Alpha", "Later"))

    def test_an_update_after_an_override_is_ordinary(self):
        self.sponsored()
        self.assertEqual(self.override("boss").returncode, 0)
        self.ok(self.coord, "ada", "update", self.item, "--title", "Later")
        r, item = self.state()
        self.assertEqual(item["title"], "Later")
        self.assertEqual(len(item["conflict_resolutions"]), 2)
        self.assertEqual(r.conflicts(), [])

    def test_a_field_the_tracker_does_not_sync_can_be_overridden(self):
        """`owner` can fork between workers but is not a sync-conflict field."""
        self.sponsored()
        w1, w2 = self.worker("o1"), self.worker("o2")
        self.ok(w1, "worker-1", "update", self.item, "--owner", "ada")
        self.ok(w2, "worker-2", "update", self.item, "--owner", "bea")
        self.combine(("worker-1", w1), ("worker-2", w2))
        for who, value in (("rick", "ada"), ("boss", "bea")):
            self.ok(self.coord, who, "resolve", self.item, "--field", "owner",
                    "--value", value, "--reason", "free this week")
        self.assertEqual(self.state()[1]["owner"], "bea")

    def test_only_the_sponsor_overrides_and_needs_a_reason(self):
        self.sponsored()
        before = self.text(self.coord)
        p = self.override("rick")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("'Alpha', chosen by rick: first", p.stderr)
        self.assertIn("Only the sponsor may override", p.stderr)
        p = self.override("boss", reason=" ")
        self.assertIn("give a reason", p.stderr)
        self.assertEqual(self.text(self.coord), before)

    def test_with_no_sponsor_configured_nobody_overrides(self):
        self.ok(self.coord, "rick", "resolve", self.item, "--field", "title",
                "--value", "Alpha", "--reason", "first")
        before = self.text(self.coord)
        p = self.override("sponsor")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("Only the sponsor may override", p.stderr)
        self.assertEqual(self.text(self.coord), before)

    def test_a_closed_item_keeps_its_status_choice(self):
        self.sponsored()
        w1, w2 = self.worker("s1"), self.worker("s2")
        self.ok(w1, "worker-1", "update", self.item, "--status", "in_progress")
        self.ok(w2, "worker-2", "update", self.item, "--status", "blocked")
        self.combine(("worker-1", w1), ("worker-2", w2))
        self.ok(self.coord, "rick", "resolve", self.item, "--field", "status",
                "--value", "in_progress", "--reason", "work goes on")
        self.ok(self.coord, "rick", "close", self.item)
        before = self.text(self.coord)
        p = run(self.coord, "boss", "resolve", self.item, "--field", "status",
                "--value", "todo", "--reason", "not done")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("use `worklog reopen`", p.stderr)
        self.assertEqual(self.text(self.coord), before)

    def test_a_sync_conflict_still_needs_take(self):
        p = run(self.coord, "rick", "conflict", self.item, "--field", "priority",
                "--local", "P2", "--remote", "P1", "--remote-rev", "r1")
        self.assertEqual(p.returncode, 0, p.stderr)
        p = run(self.coord, "rick", "resolve", self.item, "--field", "priority")
        self.assertIn("--take local|remote is required", p.stderr)


class Compaction(Workspace):
    def test_an_open_combine_conflict_survives_compaction(self):
        w1, w2 = self.worker("w1"), self.worker("w2")
        self.ok(w1, "worker-1", "update", self.item, "--title", "Alpha")
        self.ok(w2, "worker-2", "update", self.item, "--title", "Beta")
        self.combine(("worker-1", w1), ("worker-2", w2))
        p = run(self.coord, "rick", "compact", "--yes")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        r = fold.fold([self.log(self.coord),
                       os.path.join(self.coord, ".work", "done.jsonl")])
        item = r.items[self.item]
        self.assertEqual(item["title"], "Parent")
        (iid, c), = r.conflicts()
        self.assertEqual(c["kind"], "combine")
        self.ok(self.coord, "rick", "resolve", self.item, "--field", "title",
                "--value", "Alpha", "--reason", "after compaction")
        r = fold.fold([self.log(self.coord)])
        self.assertEqual(r.items[self.item]["title"], "Alpha")
        self.assertEqual(r.conflicts(), [])


if __name__ == "__main__":
    unittest.main()
