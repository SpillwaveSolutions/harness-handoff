#!/usr/bin/env python3
"""Retention: compact archives old closed items, never deletes.

Plan: docs/plans/2026-08-30-retention.md
Story: 01M19XRRZ2894K7XE59RX1EAY1
"""
from datetime import datetime, timezone
from pathlib import Path
import contextlib
import io
import itertools
import json
import os
import shutil
import sys
import subprocess
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin", "wiki-ticket"))
import compact as compact_module  # noqa: E402
from compact import compact, _retention_config  # noqa: E402
from fold import fold  # noqa: E402
import ulid  # noqa: E402


def iso_days_ago(days):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ",
                         time.gmtime(time.time() - days * 86400))


def write_log(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for line in lines:
            fh.write(json.dumps(line) + "\n")


def read_events(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def snap(paths):
    return {iid: {k: v for k, v in i.items() if not k.startswith("_")}
            for iid, i in fold(paths).items.items()}


class RetentionBase(unittest.TestCase):
    def setUp(self):
        d = tempfile.mkdtemp(prefix="worklog-retention-")
        self.addCleanup(shutil.rmtree, d, True)
        self.work = os.path.join(d, ".work")
        os.makedirs(self.work)
        self.todo = os.path.join(self.work, "todo.jsonl")
        self.done = os.path.join(self.work, "done.jsonl")
        self.archive = os.path.join(self.work, "archive.jsonl")
        self.paths = [self.todo, self.done, self.archive]

    def seed_closed_snapshot(self, item, ts, level="task", title=None):
        """A done.jsonl snapshot already carrying the close clock in `ts`."""
        return {"ev": "01A1" + item, "ts": ts, "actor": "compactor",
                "item": item, "op": "snapshot", "through": "01A0" + item,
                "set": {"level": level, "kind": "feature",
                        "title": title or item, "status": "done",
                        "resolution": "shipped"}}

    def seed_open(self, item="OPEN"):
        return {"ev": "01A9" + item, "ts": iso_days_ago(1), "actor": "r",
                "item": item, "op": "create",
                "set": {"level": "task", "kind": "ops",
                        "title": item.lower(), "status": "todo"}}

    def compact(self):
        return compact(self.todo, self.done, self.archive)


class TestManualSummary(RetentionBase):
    now = datetime(2028, 4, 30, 12, tzinfo=timezone.utc)

    def test_calendar_cutoff_retry_and_last_checkpoint(self):
        old = self.seed_closed_snapshot("OLD", "2028-02-29T11:59:59Z")
        old["set"]["checkpoint_history"] = [{"next": "Check archived fixture"}]
        boundary = self.seed_closed_snapshot("BOUNDARY", "2028-02-29T12:00:00Z")
        write_log(self.archive, [old, boundary])
        original = Path(self.archive).read_bytes()
        before = snap(self.paths)
        summary = Path(self.work, "archive-summary.md")
        self.assertEqual(compact_module.summarize_archive(self.archive, self.now), 1)
        self.assertEqual(read_events(self.archive), [boundary])
        self.assertEqual(snap(self.paths + [str(summary)]), before)
        content = summary.read_bytes()
        self.assertIn(b"Check archived fixture", content)
        # Interrupted between publishing the summary and replacing the archive.
        Path(self.archive).write_bytes(original)
        self.assertEqual(compact_module.summarize_archive(self.archive, self.now), 1)
        self.assertEqual(compact_module.summarize_archive(self.archive, self.now), 0)
        self.assertEqual(summary.read_bytes(), content)
        write_log(self.todo, [self.seed_open()])
        self.compact()
        self.assertEqual(before["OLD"], snap(self.paths + [str(summary)])["OLD"])

    def test_summary_save_failure_preserves_archive(self):
        write_log(self.archive, [self.seed_closed_snapshot("OLD", "2000-01-01T00:00:00Z")])
        original = Path(self.archive).read_bytes()
        with mock.patch.object(os, "replace", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(OSError, "disk full"):
                compact_module.summarize_archive(self.archive, self.now)
        self.assertEqual(Path(self.archive).read_bytes(), original)
        self.assertFalse(Path(self.work, "archive-summary.md").exists())

    def test_cli_serializes_with_archive_writer(self):
        old = self.seed_closed_snapshot("OLD", iso_days_ago(45))
        old["set"]["external"] = {"system": "jira", "key": "PROJ-4", "url": "https://tracker.example/browse/PROJ-4"}
        recent = self.seed_closed_snapshot("RECENT", iso_days_ago(0))
        write_log(self.archive, [old])
        root = Path(__file__).resolve().parents[1]
        cli = str(root / "bin/wiki-ticket/worklog")
        lock = compact_module._lock_logs(self.todo)
        try:
            worker = subprocess.Popen([cli, "summarize-archive", "--months", "1",
                                       "--every-copy-upgraded"],
                                      cwd=Path(self.work).parent, stdout=subprocess.PIPE)
            with self.assertRaises(subprocess.TimeoutExpired):
                worker.wait(timeout=0.2)
            write_log(self.archive, [old, recent])
        finally:
            os.close(lock)
        output, _ = worker.communicate(timeout=10)
        self.assertEqual(worker.returncode, 0, output)
        self.assertEqual(read_events(self.archive), [recent])
        show = subprocess.check_output([cli, "show", "OLD"], cwd=Path(self.work).parent)
        self.assertEqual(json.loads(show)["external"], old["set"]["external"])
        self.assertIn("https://tracker.example/browse/PROJ-4", Path(self.work, "archive-summary.md").read_text())

    def test_two_branches_that_each_summarize_merge_without_a_conflict(self):
        """The repository's own merge rules keep the entries of both sides."""
        repo = Path(self.work).parent
        attributes = Path(__file__).resolve().parents[1] / ".gitattributes"
        shutil.copy(attributes, repo / ".gitattributes")

        def git(*args):
            result = subprocess.run(
                ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
                cwd=repo, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        shared, first, second = (
            self.seed_closed_snapshot(name, "2028-01-0%dT00:00:00Z" % day)
            for day, name in enumerate(("SHARED", "FIRST", "SECOND"), 1))
        git("init", "-qb", "main")
        write_log(self.archive, [shared])
        git("add", "-A")
        git("commit", "-qm", "seed")
        for branch, extra in (("one", first), ("two", second)):
            git("checkout", "-qb", branch, "main")
            write_log(self.archive, [shared, extra])
            compact_module.summarize_archive(self.archive, self.now)
            git("add", "-A")
            git("commit", "-qm", branch)
        git("merge", "-q", "--no-edit", "one")
        summary = str(Path(self.work, "archive-summary.md"))
        self.assertEqual(set(snap([summary])), {"SHARED", "FIRST", "SECOND"})

    def test_a_new_summary_has_the_mode_of_the_archive(self):
        summary = Path(self.work, "archive-summary.md")
        for mode in (0o644, 0o664, 0o600):
            with self.subTest(mode=oct(mode)):
                summary.unlink(missing_ok=True)
                write_log(self.archive, [self.seed_closed_snapshot("OLD", "2000-01-01T00:00:00Z")])
                os.chmod(self.archive, mode)
                compact_module.summarize_archive(self.archive, self.now)
                self.assertEqual(summary.stat().st_mode & 0o777, mode)
                self.assertEqual(Path(self.archive).stat().st_mode & 0o777, mode)

    def test_invalid_archive_preserved(self):
        write_log(self.archive, [self.seed_closed_snapshot("OLD", "2000-01-01T00:00:00Z"),
                                 self.seed_closed_snapshot("BAD", "invalid")])
        original = Path(self.archive).read_bytes()
        with self.assertRaises(ValueError):
            compact_module.summarize_archive(self.archive, self.now)
        self.assertEqual(Path(self.archive).read_bytes(), original)
        self.assertFalse(Path(self.work, "archive-summary.md").exists())


class TestTheCommitThatFollowsASummary(RetentionBase):
    """hooks/pre-commit: the archive never lands without the lines that left it."""

    ADD = "git add -f .work/archive.jsonl .work/archive-summary.md"

    def setUp(self):
        super().setUp()
        # One level down, because the recovery steps copy the logs beside it.
        self.repo = Path(self.work).parent / "repo"
        self.repo.mkdir()
        self.work = str(self.repo / ".work")
        self.todo, self.done, self.archive = self.paths = [
            os.path.join(self.work, name)
            for name in ("todo.jsonl", "done.jsonl", "archive.jsonl")]
        self.summary = Path(self.work, "archive-summary.md")
        root = Path(__file__).resolve().parents[1]
        shutil.copytree(root / "hooks", self.repo / "hooks")
        os.symlink(root / "bin", self.repo / "bin")  # the printed steps run it
        self.cli = str(root / "bin/wiki-ticket/worklog")
        self.git("init", "-qb", "work")
        self.seed("FIRST")
        self.git("add", "-A")
        self.git("commit", "-qm", "seed")
        self.git("config", "core.hooksPath", "hooks")
        os.unlink(self.repo / "hooks/commit-msg")  # wants a work item; not under test

    def seed(self, name):
        """The archive: one old entry, and one that is too new to move."""
        write_log(self.archive, [self.seed_closed_snapshot(name, "2000-01-01T00:00:00Z"),
                                 self.seed_closed_snapshot("NEW", iso_days_ago(0))])

    def git(self, *args, check=True):
        result = subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
            cwd=self.repo, capture_output=True, text=True)
        if check:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def summarize(self):
        return subprocess.check_output([self.cli, "summarize-archive",
                                        "--every-copy-upgraded"],
                                       cwd=self.repo, text=True)

    def refused(self, *args):
        result = self.git("commit", "-m", "x", *args, check=False)
        self.assertNotEqual(result.returncode, 0)
        return result.stderr

    def committed_items(self):
        return set(self.committed_state())

    def state_of(self, work):
        return {iid: (item.get("title"), item.get("status")) for iid, item in snap(
            [os.path.join(work, name) for name in
             ("todo.jsonl", "done.jsonl", "archive.jsonl", "archive-summary.md")]).items()}

    def committed_state(self):
        """What a fresh clone reads."""
        with tempfile.TemporaryDirectory() as clone:
            self.git("clone", "-q", str(self.repo), clone)
            return self.state_of(os.path.join(clone, ".work"))

    def test_it_stops_until_every_copy_is_confirmed(self):
        def files():
            return {p.name: p.read_bytes() for p in Path(self.work).iterdir()
                    if p.suffix in (".jsonl", ".md")}
        before = files()
        for months in ((), ("--months", "6")):
            result = subprocess.run([self.cli, "summarize-archive", *months],
                                    cwd=self.repo, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("nothing was moved", result.stderr)
            self.assertIn("0.25.3 and older", result.stderr)
            self.assertIn("--every-copy-upgraded", result.stderr)
            self.assertEqual(files(), before)
        self.assertIn("Moved 1 archive entries", self.summarize())

    def test_the_first_summary_cannot_be_left_out(self):
        self.assertIn(self.ADD, self.summarize())
        self.git("add", "-u")
        self.assertIn(self.ADD, self.refused())
        self.assertIn(self.ADD, self.refused("-a"))
        self.assertIn(self.ADD, self.refused(".work/archive.jsonl"))
        self.git(*self.ADD.split()[1:])
        self.git("commit", "-m", "x")
        self.assertEqual(self.committed_items(), {"FIRST", "NEW"})

    def test_an_ignored_summary_cannot_be_left_out(self):
        (self.repo / ".gitignore").write_text(".work/*.md\n")
        self.summarize()
        self.git("add", "-A")
        self.assertIn(self.ADD, self.refused())
        self.git(*self.ADD.split()[1:])
        self.git("commit", "-m", "x")
        self.assertEqual(self.committed_items(), {"FIRST", "NEW"})

    def test_a_later_summary_cannot_be_left_out(self):
        self.summarize()
        self.git("add", "-A")
        self.git("commit", "-m", "x")
        self.seed("SECOND")
        self.git("add", ".work/archive.jsonl")
        self.git("commit", "-m", "compacted")
        self.summarize()
        self.git("add", ".work/archive.jsonl")
        self.assertIn(self.ADD, self.refused())
        self.git("add", "-u")
        self.git("commit", "-m", "x")
        self.assertEqual(self.committed_items(), {"FIRST", "SECOND", "NEW"})

    def lose_the_second_summary(self):
        """The committed summary lacks what the second run moved."""
        self.summarize()
        self.git("add", "-A")
        self.git("commit", "-m", "x")
        self.seed("SECOND")
        self.git("add", "-A")
        self.git("commit", "-m", "compacted")
        self.summarize()
        self.summary.unlink()

    def copies(self):
        return sorted(self.repo.parent.glob("work-log-copy.*"))

    def paste(self, error, **env):
        """Run every printed command in one go, and nothing else."""
        steps = [line for line in error.splitlines() if line.startswith("  ")]
        self.assertTrue(steps, error)
        return subprocess.run("\n".join(steps), shell=True, cwd=self.repo,
                              env=dict(os.environ, **env), capture_output=True, text=True)

    def run_as_printed(self, error):
        result = self.paste(error)
        self.assertEqual(result.returncode, 0, error + "\n" + result.stderr)

    def follow_the_advice(self, error):
        self.run_as_printed(error)
        # When everything is back as committed, nothing is left to commit.
        self.git("commit", "--allow-empty", "-m", "x")

    def test_a_missing_summary_comes_back_with_every_entry(self):
        self.lose_the_second_summary()
        self.assertIn("git restore", self.refused("-a"))
        self.git("add", ".work/archive.jsonl")
        self.follow_the_advice(self.refused())
        self.assertEqual(self.committed_items(), {"FIRST", "SECOND", "NEW"})

    def test_a_deleted_summary_comes_back_with_every_entry(self):
        self.lose_the_second_summary()
        self.git("add", "-u")
        self.follow_the_advice(self.refused())
        self.assertEqual(self.committed_items(), {"FIRST", "SECOND", "NEW"})

    def write_logs(self, committed):
        """OPEN in the todo log, and one closed item in each other log."""
        for path in (*self.paths, self.summary):
            Path(path).unlink(missing_ok=True)
        write_log(self.todo, [self.seed_open()])
        if "summary" in committed:
            write_log(self.archive, [self.seed_closed_snapshot("SUMMED", "2000-01-01T00:00:00Z")])
            self.summarize()
            os.unlink(self.archive)
        if "archive" in committed:
            self.seed("FIRST")
        if "done" in committed:
            write_log(self.done, [self.seed_closed_snapshot("CLOSED", iso_days_ago(400))])
        else:       # closed since the last compaction: only in the todo log
            write_log(self.todo, [self.seed_open(), dict(
                self.seed_closed_snapshot("CLOSED", iso_days_ago(400)), actor="r")])
        self.git("add", "-fA", ".work")
        self.git("commit", "--no-verify", "--allow-empty", "-m", "state")

    def test_the_printed_steps_work_in_every_state(self):
        """Every mix of files in the last commit, with and without a compaction
        since, and each way to lose the summary."""
        lost = {"staged, then deleted": ["add -fA .work", "RM"],
                "deleted, archive staged": ["RM", "add -f .work/archive.jsonl"],
                "deleted, all staged": ["RM", "add -fA .work"],
                "staged, deleted, staged": ["add -fA .work", "RM", "add -u"]}
        undetected, checked = [], 0
        for committed in itertools.product(*[("", name) for name in ("done", "archive", "summary")]):
            for compacted in (False, True):
                for how, steps in lost.items():
                    state = (committed, compacted, how)
                    self.write_logs(committed)
                    if compacted:
                        self.compact()
                    if not os.path.exists(self.archive) and not how.endswith("all staged"):
                        continue    # no archive to stage; one way to lose the summary is left
                    want = self.state_of(self.work)
                    self.summarize()
                    if not self.summary.exists():
                        continue
                    for step in steps:
                        if step == "RM":
                            self.summary.unlink()
                        else:
                            self.git(*step.split())
                    with self.subTest(state=state):
                        checked += 1
                        copies = len(self.copies())
                        result = self.git("commit", "-m", "x", check=False)
                        if result.returncode == 0:
                            undetected.append(state)
                            continue
                        self.follow_the_advice(result.stderr)
                        self.assertEqual(self.committed_state(), want)
                        self.assertEqual(len(self.copies()), copies + 1)
        # Only a first summary that is gone from the index too, as documented.
        for committed, _compacted, how in undetected:
            self.assertNotIn("summary", committed)
            self.assertNotEqual(how, "staged, then deleted")
        self.assertEqual((checked, len(undetected)), (43, 15))

    def test_a_failed_copy_stops_the_steps(self):
        """The copy is the only place that keeps LATE, which was recorded after
        the compaction that the steps undo."""
        self.write_logs(["done", "archive"])
        self.compact()
        late = dict(self.seed_open("LATE"), ev=ulid.new())
        with open(self.todo, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(late) + "\n")
        self.summarize()
        self.git("add", "-A")
        self.summary.unlink()
        error = self.refused()

        def files():
            return {p.name: p.read_bytes() for p in Path(self.work).iterdir()}
        before, index = files(), self.git("diff", "--cached").stdout
        broken = self.repo.parent / "broken"
        broken.mkdir()
        for name in ("mktemp", "cp"):
            tool = broken / name
            tool.write_text("#!/bin/sh\nexit 1\n")
            tool.chmod(0o755)
            failed = self.paste(error, PATH=f"{broken}{os.pathsep}{os.environ['PATH']}")
            self.assertNotEqual(failed.returncode, 0, name)
            self.assertEqual((files(), self.git("diff", "--cached").stdout),
                             (before, index), name)
            tool.unlink()
        for empty in self.copies():
            empty.rmdir()       # made before the copy failed
        # A retry works. LATE is in the copy, and is recorded and staged again.
        self.run_as_printed(error)
        self.assertIn("git add -A .work again", error)
        copy, = self.copies()
        self.assertIn("LATE", self.state_of(copy / ".work"))
        with open(self.todo, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(late) + "\n")
        self.git("add", "-A", ".work")
        self.git("commit", "-m", "x")
        self.assertEqual(self.committed_items(), {"FIRST", "NEW", "CLOSED", "OPEN", "LATE"})

    def test_steps_that_stop_halfway_can_be_finished(self):
        """The restore ran and nothing was staged. The next message has no
        file to restore, and prints no such command."""
        self.write_logs(["done"])
        self.compact()
        self.summarize()
        self.git("add", "-fA", ".work")
        self.summary.unlink()
        self.git("restore", "--source=HEAD", "--staged", "--worktree",
                 ".work/todo.jsonl", ".work/done.jsonl")
        error = self.refused()
        self.assertNotIn("git restore", error)
        self.follow_the_advice(error)
        self.assertEqual(self.committed_items(), {"CLOSED", "OPEN"})

    def test_a_loss_that_is_committed_comes_back_from_the_commit_before(self):
        """The steps in the CLI guide, "After the commit"."""
        logs = [".work/todo.jsonl", ".work/done.jsonl", ".work/archive.jsonl"]
        for committed, compacted in ((["done", "archive"], True),
                                     (["done", "archive"], False),
                                     (["archive"], False), (["done"], True)):
            with self.subTest(committed=committed, compacted=compacted):
                self.write_logs(committed)
                if compacted:
                    self.compact()
                want = self.state_of(self.work)
                self.summarize()
                self.summary.unlink()
                self.git("add", "-u")
                self.git("add", *[log for log in logs if (self.repo / log).exists()])
                self.git("commit", "-m", "bad")
                bad = self.git("rev-parse", "HEAD").stdout.strip()
                self.assertNotEqual(self.committed_state(), want)
                with open(self.todo, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps(dict(self.seed_open("LATER"), ev=ulid.new())) + "\n")
                self.git("commit", "-am", "later work")
                found = self.git("log", "--format=%H", "--", *logs[1:]).stdout.split()
                self.assertEqual(found[0], bad)
                changed = self.git("diff", "--stat", bad + "^", "--", logs[1]).stdout
                self.assertEqual(bool(changed), compacted)
                has = self.git("ls-tree", "--name-only", bad + "^", ".work/").stdout.split()
                restore = [log for log in (logs if changed else logs[2:]) if log in has]
                self.git("restore", "--source=" + bad + "^", "--staged", "--worktree", *restore)
                self.summarize()
                self.git("add", "-A", ".work")
                self.git("commit", "-m", "x")
                state = self.committed_state()
                self.assertEqual("LATER" in state, not compacted)
                state.pop("LATER", None)
                self.assertEqual(state, want)

    def test_a_staged_first_summary_that_is_lost_comes_back(self):
        self.summarize()
        self.git("add", "-A")
        self.summary.unlink()
        self.follow_the_advice(self.refused())
        self.assertEqual(self.committed_items(), {"FIRST", "NEW"})

    def test_the_summary_alone_cannot_be_deleted_or_moved(self):
        self.summarize()
        self.git("add", "-A")
        self.git("commit", "-m", "x")
        self.git("mv", ".work/archive-summary.md", "history.md")
        self.assertIn("git restore", self.refused())
        self.git("reset", "-q", "--hard")
        self.git("rm", "-q", ".work/archive-summary.md")
        self.assertIn("git restore", self.refused())

    def test_a_merge_cannot_bring_in_the_deletion(self):
        self.summarize()
        self.git("add", "-A")
        self.git("commit", "-m", "x")
        self.git("checkout", "-qb", "other")
        self.git("rm", "-q", ".work/archive-summary.md")
        self.git("commit", "--no-verify", "-m", "deleted")
        self.git("checkout", "-q", "work")
        (self.repo / "note.txt").write_text("x")
        self.git("add", "note.txt")
        self.git("commit", "-m", "x")
        merged = self.git("merge", "--no-edit", "other", check=False)
        self.assertNotEqual(merged.returncode, 0)
        self.assertIn("git merge --abort", merged.stderr)

    def test_a_commit_without_the_archive_passes(self):
        self.summarize()
        (self.repo / "note.txt").write_text("x")
        self.git("add", "note.txt")
        self.git("commit", "-m", "x")

    def test_a_compaction_that_prunes_a_reopened_item_passes(self):
        self.summarize()
        write_log(self.todo, [{"ev": ulid.new(), "ts": iso_days_ago(0), "actor": "r",
                               "item": "NEW", "op": "reopen", "set": {"status": "todo"}}])
        self.git("add", "-A")
        self.git("commit", "-m", "x")
        self.compact()
        self.assertEqual(read_events(self.archive), [])
        self.git("add", "-u")
        self.git("commit", "-m", "x")
        self.assertIn(".work/archive.jsonl", self.git("show", "--stat", "HEAD").stdout)
        self.assertEqual(snap(self.paths)["NEW"]["status"], "todo")

    def test_nothing_to_stage_when_nothing_moved(self):
        self.summarize()
        self.assertNotIn("git add", self.summarize())


class TestAgeEviction(RetentionBase):
    def test_old_task_moves_to_archive_and_fold_is_preserved(self):
        write_log(self.todo, [self.seed_open()])
        write_log(self.done, [
            self.seed_closed_snapshot("OLD", iso_days_ago(400), "task"),
            self.seed_closed_snapshot("NEW", iso_days_ago(10), "task"),
        ])
        before = snap(self.paths)
        self.compact()
        after = snap(self.paths)
        self.assertEqual(before, after)
        done_ids = {e.get("item") for e in read_events(self.done) if e.get("item")}
        arch_ids = {e.get("item") for e in read_events(self.archive) if e.get("item")}
        self.assertIn("OLD", arch_ids)
        self.assertNotIn("OLD", done_ids)
        self.assertIn("NEW", done_ids)
        self.assertNotIn("NEW", arch_ids)
        self.assertIn("OPEN", fold([self.todo]).items)

    def test_epic_200_days_old_stays_in_done(self):
        write_log(self.todo, [self.seed_open()])
        write_log(self.done, [self.seed_closed_snapshot("EP", iso_days_ago(200), "epic")])
        self.compact()
        done_ids = {e.get("item") for e in read_events(self.done) if e.get("item")}
        self.assertIn("EP", done_ids)
        self.assertFalse(os.path.exists(self.archive) and read_events(self.archive))

    def test_unparseable_ts_is_not_evicted(self):
        write_log(self.todo, [self.seed_open()])
        write_log(self.done, [self.seed_closed_snapshot("BAD", "not-a-date", "task")])
        self.compact()
        done_ids = {e.get("item") for e in read_events(self.done) if e.get("item")}
        self.assertIn("BAD", done_ids)


class TestArchivedPrerequisiteInRoadmap(RetentionBase):
    """Compaction archives a shipped prerequisite; the roadmap still resolves it."""

    def test_archived_prerequisite_does_not_block(self):
        from render_roadmap import render
        waiter = self.seed_open("WAITER")
        waiter["set"].update({"priority": "P2", "depends_on": ["OLDDEP"]})
        write_log(self.todo, [waiter])
        write_log(self.done, [self.seed_closed_snapshot("OLDDEP", iso_days_ago(400))])
        self.compact()
        self.assertIn("OLDDEP", {e.get("item") for e in read_events(self.archive)})
        self.assertNotIn("OLDDEP", fold([self.todo, self.done]).items)
        out = render([self.todo, self.done], archive_paths=[self.archive])
        self.assertIn("0 blocked", out)
        self.assertNotIn("OLDDEP", out)
        stale = render([self.todo, self.done], archive_paths=())
        self.assertIn("OLDDEP (missing)", stale)


class TestFifoCap(RetentionBase):
    def test_cap_archives_oldest_parseable_first(self):
        cfg = os.path.join(self.work, "config.yml")
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write("retention:\n  task_days: 36500\n  cap: 2\n")
        events = [
            self.seed_closed_snapshot("A", iso_days_ago(80), "task"),
            self.seed_closed_snapshot("B", iso_days_ago(40), "task"),
            self.seed_closed_snapshot("C", iso_days_ago(10), "task"),
        ]
        write_log(self.todo, [self.seed_open()])
        write_log(self.done, events)
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        done_ids = {e.get("item") for e in read_events(self.done) if e.get("item")}
        arch_ids = {e.get("item") for e in read_events(self.archive) if e.get("item")}
        self.assertIn("A", arch_ids)
        self.assertNotIn("A", done_ids)
        self.assertEqual(done_ids & {"B", "C"}, {"B", "C"})


class TestReopenFromArchive(RetentionBase):
    def test_reopen_prunes_archive_and_item_is_open(self):
        write_log(self.todo, [self.seed_open("KEEP")])
        write_log(self.done, [self.seed_closed_snapshot("OLD", iso_days_ago(400), "task")])
        self.compact()
        self.assertIn("OLD", {e.get("item") for e in read_events(self.archive)})
        with open(self.todo, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({
                "ev": "01ZREOPENOLD", "ts": iso_days_ago(0),
                "actor": "r", "item": "OLD", "op": "reopen",
                "set": {"status": "todo"},
            }) + "\n")
        self.compact()
        self.assertIn("OLD", fold([self.todo]).items)
        self.assertEqual(fold([self.todo]).items["OLD"]["status"], "todo")
        arch_ids = {e.get("item") for e in read_events(self.archive) if e.get("item")}
        self.assertNotIn("OLD", arch_ids)


class TestNeverDeletes(RetentionBase):
    def snapshots(self, items, copies):
        for item in range(items):
            for n in range(copies):
                row = self.seed_closed_snapshot("I%03d" % item,
                                                iso_days_ago(400 - n))
                yield dict(row, ev=row["ev"] + str(n))

    def test_the_cost_of_pruning_stays_under_its_limit(self):
        """Pruning reads each line of the archive once, and folds nothing."""
        for items, copies in ((20, 4), (500, 4), (20, 100)):
            rows = list(self.snapshots(items, copies))
            text, arriving = ("".join(json.dumps(r) + "\n" for r in part)
                              for part in (rows[::2], rows[1::2]))
            read = []

            def counted(line):
                read.append(line)
                return json.JSONDecoder().decode(line)
            with mock.patch.object(compact_module.json, "loads", counted), \
                    mock.patch.object(compact_module, "fold") as folded:
                left = compact_module._prune_archive_text(
                    text, set(), "archive", arriving)
            with self.subTest(items=items, copies=copies):
                folded.assert_not_called()
                self.assertLessEqual(len(read), len(rows))
                self.assertEqual(left, text)

    def test_a_closed_item_with_a_conflict_does_not_grow(self):
        """A run writes it again only when something about it changed."""
        old = self.seed_closed_snapshot("OLD", iso_days_ago(10))
        conflict = {"ev": old["ev"] + "1", "ts": old["ts"], "actor": "x",
                    "item": "OLD", "op": "conflict",
                    "set": {"field": "title", "local": "a", "remote": "b"}}
        write_log(self.done, [old, conflict])
        write_log(self.todo, [])

        def lines_after(*events):
            with open(self.todo, "a", encoding="utf-8") as fh:
                for event in events:
                    fh.write(json.dumps(event) + "\n")
            before = snap(self.paths)
            self.compact()
            self.assertEqual(before, snap(self.paths))
            return len(_lines_for(self.done, "OLD"))
        self.assertEqual([lines_after(self.seed_open("OPEN%d" % n))
                          for n in range(4)], [2] * 4)
        # A second, equal conflict is a change: the snapshot has both.
        self.assertEqual(lines_after(
            self.seed_open("OPEN4"), dict(conflict, ev=ulid.new())), 5)
        self.assertEqual(lines_after(self.seed_open("OPEN5")), 5)

    def test_pruning_drops_only_a_line_that_is_there_twice(self):
        first, equal = (json.dumps(r) + "\n" for r in self.snapshots(1, 2))
        for text, arriving, left in (
                (first + equal + first, "", first + equal),
                (first + equal, equal, first), (first, first, "")):
            with self.subTest(left=left):
                self.assertEqual(compact_module._prune_archive_text(
                    text, set(), "archive", arriving), left)

    def test_archive_is_union_merge(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, ".gitattributes"), encoding="utf-8") as fh:
            self.assertIn(".work/archive.jsonl merge=union", fh.read())

    def test_archived_item_still_showable_via_archive_fold(self):
        write_log(self.todo, [self.seed_open()])
        write_log(self.done, [self.seed_closed_snapshot("OLD", iso_days_ago(400), "task")])
        self.compact()
        self.assertIn("OLD", fold(self.paths).items)
        self.assertEqual(fold(self.paths).items["OLD"]["status"], "done")
        self.assertNotIn("OLD", fold([self.todo, self.done]).items)


def _ids(path):
    return {e.get("item") for e in read_events(path) if e.get("item")}


def _lines_for(path, item):
    return [e for e in read_events(path) if e.get("item") == item]


class TestArchiveStability(RetentionBase):
    """P0 (v0.24.10 review): an archived item must not come back into
    done.jsonl on the next active night, and the archive must not grow."""

    def test_archived_item_stays_archived_across_active_nights(self):
        write_log(self.todo, [self.seed_open("OPEN1")])
        write_log(self.done, [self.seed_closed_snapshot("OLD", iso_days_ago(400), "task")])
        self.compact()
        self.assertIn("OLD", _ids(self.archive))
        self.assertNotIn("OLD", _ids(self.done))
        with open(self.archive, encoding="utf-8") as fh:
            archive_bytes = fh.read()
        for n in (2, 3):
            with open(self.todo, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(self.seed_open("OPEN%d" % n)) + "\n")
            before = snap(self.paths)
            self.compact()
            self.assertEqual(before, snap(self.paths))
            self.assertNotIn("OLD", _ids(self.done), "cycle %d re-snapshotted OLD" % n)
            self.assertEqual(len(_lines_for(self.archive, "OLD")), 1)
            with open(self.archive, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), archive_bytes)


class TestCapCountsDoneOnly(RetentionBase):
    def test_archived_items_do_not_consume_cap_slots(self):
        cfg = os.path.join(self.work, "config.yml")
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write("retention:\n  task_days: 36500\n  cap: 3\n")
        write_log(self.archive, [self.seed_closed_snapshot("A%d" % i, iso_days_ago(500), "task")
                                 for i in range(5)])
        write_log(self.todo, [self.seed_open()])
        write_log(self.done, [self.seed_closed_snapshot("B", iso_days_ago(40), "task"),
                              self.seed_closed_snapshot("C", iso_days_ago(10), "task")])
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        self.assertEqual(_ids(self.done) & {"B", "C"}, {"B", "C"})
        self.assertEqual(len(read_events(self.archive)), 5)


class TestUnparseableNeverCapped(RetentionBase):
    def test_cap_zero_keeps_unparseable_ts(self):
        cfg = os.path.join(self.work, "config.yml")
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write("retention:\n  task_days: 36500\n  cap: 0\n")
        write_log(self.todo, [self.seed_open()])
        write_log(self.done, [self.seed_closed_snapshot("BAD", "not-a-date", "task"),
                              self.seed_closed_snapshot("GOOD", iso_days_ago(10), "task")])
        self.compact()
        self.assertIn("BAD", _ids(self.done))
        self.assertNotIn("BAD", _ids(self.archive))
        self.assertIn("GOOD", _ids(self.archive))


class TestParentVeto(RetentionBase):
    def _story(self, ts):
        e = self.seed_closed_snapshot("ST", ts, "story")
        e["set"]["parent"] = "EP"
        return e

    def test_live_child_pins_parent_until_the_child_leaves(self):
        cfg = os.path.join(self.work, "config.yml")
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write("retention:\n  epic_days: 0\n  story_days: 36500\n")
        write_log(self.todo, [self.seed_open("OPEN1")])
        write_log(self.done, [self.seed_closed_snapshot("EP", iso_days_ago(5), "epic"),
                              self._story(iso_days_ago(5))])
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        self.assertIn("EP", _ids(self.done))
        self.assertIn("ST", _ids(self.done))
        self.assertFalse(os.path.exists(self.archive) and read_events(self.archive))
        # The story ages out: the epic goes with it, not before it.
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write("retention:\n  epic_days: 0\n  story_days: 0\n")
        with open(self.todo, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(self.seed_open("OPEN2")) + "\n")
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        self.assertEqual(_ids(self.archive) & {"EP", "ST"}, {"EP", "ST"})
        self.assertFalse(_ids(self.done) & {"EP", "ST"})


class TestUpdateAfterArchive(RetentionBase):
    def test_reclosed_item_keeps_one_snapshot_in_done_and_the_archived_one(self):
        write_log(self.todo, [self.seed_open("KEEP")])
        write_log(self.done, [self.seed_closed_snapshot("OLD", iso_days_ago(400), "task")])
        self.compact()
        self.assertIn("OLD", _ids(self.archive))
        with open(self.todo, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ev": "01ZZOLD1REOPEN", "ts": iso_days_ago(0), "actor": "r",
                                 "item": "OLD", "op": "reopen", "set": {"status": "todo"}}) + "\n")
            fh.write(json.dumps({"ev": "01ZZOLD2CLOSE", "ts": iso_days_ago(0), "actor": "r",
                                 "item": "OLD", "op": "close",
                                 "set": {"status": "done", "resolution": "wontfix"}}) + "\n")
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        self.assertEqual(len(_lines_for(self.done, "OLD")), 1)
        # It holds what is known of the first close, for a branch that merges
        # later (fold.py, close results). More runs do not add to it.
        self.assertEqual(len(_lines_for(self.archive, "OLD")), 1)
        self.assertEqual(fold(self.paths).items["OLD"]["resolution"], "wontfix")


class TestArchiveDedupeByItem(RetentionBase):
    def test_an_older_snapshot_that_differs_stays_and_the_newest_wins(self):
        first = self.seed_closed_snapshot("DUP", iso_days_ago(500), "task", title="first")
        second = self.seed_closed_snapshot("DUP", iso_days_ago(300), "task", title="second")
        second["ev"] = "01A2DUP"
        second["through"] = "01A1DUP"
        # Without the stamp each one says that it may have hidden a close, and
        # then both stay (fold.py, close results, rules 1 and 4).
        for snapshot in (first, second):
            snapshot["judged"] = True
            snapshot["set"]["close_results"] = [
                {"ev": "01A0DUP", "kind": "unrecorded"}]
        write_log(self.archive, [first, second])
        write_log(self.todo, [self.seed_open()])
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        lines = _lines_for(self.archive, "DUP")
        self.assertEqual([e["ev"] for e in lines], ["01A1DUP", "01A2DUP"])
        self.assertEqual(fold(self.paths).items["DUP"]["title"], "second")

    def test_two_snapshots_from_an_older_version_both_stay(self):
        """Each may have hidden a close of its own, so neither is spare."""
        first = self.seed_closed_snapshot("DUP", iso_days_ago(500), "task")
        second = dict(first, ev="01A2DUP", through="01A1DUP")
        write_log(self.archive, [first, second])
        write_log(self.todo, [self.seed_open()])
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        self.assertEqual([e["ev"] for e in _lines_for(self.archive, "DUP")],
                         ["01A1DUP", "01A2DUP"])
        self.assertEqual(
            [r["ev"] for r in fold(self.paths).items["DUP"]["close_results"]],
            ["01A0DUP", "01A1DUP"])

    def test_a_late_event_between_two_snapshots_after_a_compaction(self):
        """A branch that merges after the compaction changes the item in the
        same way as one that merged before it."""
        first = self.seed_closed_snapshot("DUP", iso_days_ago(500), "task")
        first["judged"] = True
        first["set"]["close_results"] = [{"ev": "01A0DUP", "kind": "unrecorded"}]
        second = dict(first, ev="01A4DUP", through="01A3DUP")
        late = {"ev": "01A2DUP", "ts": iso_days_ago(400), "actor": "r",
                "item": "DUP", "op": "reopen"}
        found = []
        for compact_first in (False, True):
            write_log(self.archive, [first, second])
            write_log(self.done, [])
            write_log(self.todo, [self.seed_open()])
            if compact_first:
                self.compact()
                self.assertEqual(len(_lines_for(self.archive, "DUP")), 2)
            with open(self.todo, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(late) + "\n")
            found.append(fold(self.paths).items["DUP"])
        self.assertEqual(found[0], found[1])


class TestCorruptArchiveLine(RetentionBase):
    def test_a_line_that_the_fold_skips_stays_and_stops_nothing(self):
        odd = [{"op": "snapshot", "item": "OLD"}, {"ev": "01A2X", "op": "update"},
               {"ev": "01A2Y", "item": "OLD"}, {"note": "x"}]
        write_log(self.archive, odd + [
            self.seed_closed_snapshot("OLD", iso_days_ago(500), "task")])
        write_log(self.todo, [self.seed_open()])
        before = snap(self.paths)
        self.compact()
        self.assertEqual(before, snap(self.paths))
        with open(self.archive, encoding="utf-8") as fh:
            kept = [json.loads(line) for line in fh]
        self.assertEqual([e for e in odd if e in kept], odd)

    def test_garbage_line_is_dropped_with_a_warning(self):
        write_log(self.archive, [self.seed_closed_snapshot("OLD", iso_days_ago(500), "task")])
        with open(self.archive, "a", encoding="utf-8") as fh:
            fh.write("{this is not json\n")
        write_log(self.todo, [self.seed_open()])
        before = snap(self.paths)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.compact()
        self.assertEqual(before, snap(self.paths))
        self.assertIn("dropping unparseable line", err.getvalue())
        with open(self.archive, encoding="utf-8") as fh:
            for line in fh:
                json.loads(line)
        self.assertIn("OLD", _ids(self.archive))


class TestConfigWarnings(unittest.TestCase):
    def test_ignored_values_warn_and_keep_defaults(self):
        d = tempfile.mkdtemp(prefix="worklog-retention-cfg-")
        self.addCleanup(shutil.rmtree, d, True)
        cfg = os.path.join(d, "config.yml")
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write("retention:\n  task_days: -5\n  story_days: 1.5\n"
                     "  nested:\n    cap: 7\n  bogus: 3\n  cap: 0\n")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            ages, cap = _retention_config(cfg)
        self.assertEqual(ages["task"], 90)
        self.assertEqual(ages["story"], 180)
        self.assertEqual(cap, 0)
        out = err.getvalue()
        for key in ("task_days", "story_days", "bogus"):
            self.assertIn("retention.%s" % key, out)
        self.assertNotIn("retention.cap", out)


if __name__ == "__main__":
    unittest.main()
