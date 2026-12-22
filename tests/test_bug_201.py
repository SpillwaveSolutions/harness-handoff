#!/usr/bin/env python3
"""#201: a compaction commit re-rendered docs/roadmap.md.

Since #190 compaction runs after every merge, and Rick asked that the
roadmap change only on demand and at release. Compaction wrote snapshot and
compact lines with their own ULID and sha, and the roadmap stamps
`generated_at` and `git_hash` from the newest event, so every compaction
moved the roadmap (and the IA manifest) although no item changed. An
eviction also moved `source_hash` and epic counts, because the roadmap
folded todo+done only.

The invariant: compaction moves events between files and must not change
any derived doc. Compactor lines carry the provenance of the log they
folded (`prov_ev`, `prov_git`), and the roadmap folds the archive too.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from test_bug_compact_ia_drift import (  # noqa: E402
    ROOT, SandboxRepo, git, iso_days_ago, write_jsonl, OPEN)
sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
import render_roadmap  # noqa: E402


def ev(n, **kw):
    e = {"ev": "01J8X%04dA0000000000000000" % n, "ts": "t", "actor": "t",
         "item": "I%d" % n, "op": "create",
         "set": {"title": "t", "status": "todo"}}
    e.update(kw)
    return e


class TestProvenanceEvent(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="worklog-201-")
        self.addCleanup(shutil.rmtree, self.d, True)
        self.p = os.path.join(self.d, "todo.jsonl")

    def prov(self, events):
        write_jsonl(self.p, events)
        return render_roadmap.provenance_event([self.p])

    def test_a_compactor_line_counts_as_what_it_folded(self):
        got = self.prov([
            ev(1, git="aaaaaaa"),
            ev(9, actor="compactor", op="compact", git="bbbbbbb",
               prov_ev=ev(1)["ev"], prov_git="aaaaaaa"),
        ])
        self.assertEqual(got, {"ev": ev(1)["ev"], "git": "aaaaaaa"})

    def test_an_old_compactor_line_counts_as_itself(self):
        got = self.prov([ev(1, git="aaaaaaa"),
                         ev(9, actor="compactor", op="compact", git="bbbbbbb")])
        self.assertEqual(got, {"ev": ev(9)["ev"], "git": "bbbbbbb"})

    def test_a_later_real_event_wins(self):
        got = self.prov([
            ev(9, actor="compactor", op="snapshot", prov_ev=ev(1)["ev"]),
            ev(5, git="ccccccc"),
        ])
        self.assertEqual(got, {"ev": ev(5)["ev"], "git": "ccccccc"})

    def test_a_malformed_prov_ev_counts_as_itself(self):
        """Round 4 C4: only a real ULID stands in for the compactor line."""
        for bad in ("x", 7, None, "Z" * 26, "8" + "0" * 25):
            got = self.prov([ev(1, git="aaaaaaa"),
                             ev(9, actor="compactor", op="snapshot",
                                git="bbbbbbb", prov_ev=bad, prov_git="ccccccc")])
            self.assertEqual(got, {"ev": ev(9)["ev"], "git": "bbbbbbb"}, bad)

    def test_prov_without_a_sha_records_none(self):
        got = self.prov([ev(9, actor="compactor", op="snapshot",
                            git="bbbbbbb", prov_ev=ev(1)["ev"])])
        self.assertEqual(got, {"ev": ev(1)["ev"]})

    def test_empty_and_missing_logs(self):
        self.assertIsNone(self.prov([]))
        self.assertIsNone(render_roadmap.provenance_event(
            [os.path.join(self.d, "nope.jsonl")]))

    def test_the_watermark_still_reads_raw_ulids(self):
        write_jsonl(self.p, [ev(1), ev(9, actor="compactor", op="compact",
                                       prov_ev=ev(1)["ev"])])
        self.assertEqual(render_roadmap.max_ev([self.p]), ev(9)["ev"])


class TestInventoryKeepsTheRoadmapHash(unittest.TestCase):
    """Council round 2 F5 (#209): the docs index must carry the roadmap's
    source_hash exactly, including a leading zero, as a string."""

    def test_a_leading_zero_hash_survives_the_front_matter_round_trip(self):
        import ia
        text = render_roadmap.render([], archive_paths=())
        head, rest = text.split("source_hash: ", 1)
        old, tail = rest.split("\n", 1)
        self.assertTrue(old.startswith('"'), "source_hash must be quoted")
        text = head + 'source_hash: "03087172"\n' + tail
        meta = ia.parse_front_matter(text)[0]
        self.assertEqual(meta["source_hash"], "03087172")

    def test_this_repos_inventory_matches_the_roadmap(self):
        import ia
        with open(os.path.join(ROOT, "docs", "roadmap.md"), encoding="utf-8") as fh:
            fm = ia.parse_front_matter(fh.read())[0]
        with open(os.path.join(ROOT, "docs", ".index", "_inventory.json"),
                  encoding="utf-8") as fh:
            inv = json.load(fh)
        rec = [d for d in inv["docs"] if d.get("source") == "docs/roadmap.md"]
        self.assertEqual(len(rec), 1)
        self.assertIsInstance(rec[0]["source_hash"], str)
        self.assertEqual(rec[0]["source_hash"], fm["source_hash"])


class TestCompactionLeavesDocsAlone(SandboxRepo):
    """Replays the compaction workflow's steps; docs/ must not change."""

    def setUp(self):
        super().setUp()
        # A sha on the newest real event, so git_hash is exercised.
        write_jsonl(".work/todo.jsonl", [{
            "ev": "01A9%022d" % 9, "ts": iso_days_ago(1), "actor": "t",
            "item": OPEN, "op": "create", "git": "abcdef1",
            "set": {"level": "task", "kind": "ops", "title": "open",
                    "status": "todo"}}])
        shutil.copytree(os.path.join(ROOT, "bin"), "bin")
        shutil.copytree(os.path.join(ROOT, "hooks"), "hooks")
        git("init", "-q", "-b", "main")
        git("config", "user.email", "t@test.invalid")
        git("config", "user.name", "t")
        self.run_ok("bin/wiki-ticket/worklog", "roadmap-render")
        self.run_ok("bin/wiki-ticket/worklog", "ia-index")
        git("add", "-A")
        git("commit", "-qm", "seed", "--no-verify")

    def run_ok(self, *cmd):
        r = subprocess.run(list(cmd), capture_output=True, text=True,
                           env=dict(os.environ, WORKLOG_SKIP_BRANCH_GUARD="1"))
        self.assertEqual(r.returncode, 0,
                         "%s failed:\n%s%s" % (" ".join(cmd), r.stdout, r.stderr))
        return r

    def regenerate(self):
        for step in ("roadmap-render", "ia-inventory", "ia-manifest"):
            self.run_ok("bin/wiki-ticket/worklog", step)

    def changed_docs(self):
        return subprocess.run(["git", "status", "--porcelain", "docs"],
                              capture_output=True, text=True).stdout

    def test_an_evicting_compaction_touches_only_the_logs(self):
        self.run_ok(sys.executable, "bin/wiki-ticket/compact.py")
        self.assertTrue(os.path.exists(".work/archive.jsonl"),
                        "precondition: eviction ran")
        self.regenerate()
        self.assertEqual(self.changed_docs(), "")
        with open("docs/roadmap.md", encoding="utf-8") as fh:
            self.assertIn('git_hash: "abcdef1"', fh.read())
        git("add", "-A")
        self.run_ok("hooks/pre-commit")

    def test_every_line_compaction_writes_carries_the_provenance(self):
        """Council round 3 F7: archive.jsonl too. Eviction moves done
        snapshots verbatim; a moved line was already in the folded log, so
        it keeps whatever it had. Every other compactor line is new and
        must carry this run's provenance."""
        with open(".work/done.jsonl", encoding="utf-8") as fh:
            before = [json.loads(l) for l in fh.read().splitlines()]
        self.run_ok(sys.executable, "bin/wiki-ticket/compact.py")
        self.assertTrue(os.path.exists(".work/archive.jsonl"),
                        "precondition: eviction ran")
        stamped, moved = set(), 0
        for path in (".work/todo.jsonl", ".work/done.jsonl",
                     ".work/archive.jsonl"):
            with open(path, encoding="utf-8") as fh:
                for line in fh.read().splitlines():
                    e = json.loads(line)
                    if e.get("actor") != "compactor":
                        continue
                    if e in before:
                        moved += path == ".work/archive.jsonl"
                        continue
                    stamped.add(path)
                    self.assertEqual(e.get("prov_ev"), "01A9%022d" % 9, path)
                    self.assertEqual(e.get("prov_git"), "abcdef1", path)
        self.assertEqual(stamped, {".work/todo.jsonl", ".work/done.jsonl"})
        self.assertGreater(moved, 0, "eviction moved the done snapshots")

    def test_a_second_compaction_after_new_work_moves_only_with_the_work(self):
        self.run_ok(sys.executable, "bin/wiki-ticket/compact.py")
        self.regenerate()
        git("add", "-A")
        git("commit", "-qm", "compact", "--no-verify")
        with open(".work/todo.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps({
                "ev": "01B0%022d" % 1, "ts": iso_days_ago(0), "actor": "t",
                "item": OPEN, "op": "update", "git": "1234567",
                "set": {"status": "in_progress"}}) + "\n")
        self.regenerate()
        self.assertIn("docs/roadmap.md", self.changed_docs(),
                      "the new work must move the roadmap")
        with open("docs/roadmap.md", encoding="utf-8") as fh:
            self.assertIn('git_hash: "1234567"', fh.read())
        git("add", "-A")
        git("commit", "-qm", "work", "--no-verify")
        self.run_ok(sys.executable, "bin/wiki-ticket/compact.py")
        self.regenerate()
        self.assertEqual(self.changed_docs(), "")

    def test_a_ticket_link_is_a_real_change_and_is_rendered(self):
        """Council round 2 F2: with sync_owner: ci, per-merge ticket sync
        writes link events. They are not compactor lines, so they move the
        roadmap (the ticket key and the provenance stamp), and the
        compaction workflow's render step keeps the invariants green. This
        is the one per-merge roadmap change, and only under sync_owner: ci."""
        self.run_ok("bin/wiki-ticket/worklog", "link", OPEN, "--system",
                    "github", "--key", "#42", "--force")
        self.regenerate()
        self.assertIn("docs/roadmap.md", self.changed_docs())
        with open("docs/roadmap.md", encoding="utf-8") as fh:
            self.assertIn("#42", fh.read())
        git("add", "-A")
        self.run_ok("hooks/pre-commit")


if __name__ == "__main__":
    unittest.main()
