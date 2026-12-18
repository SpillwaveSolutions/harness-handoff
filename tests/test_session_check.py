#!/usr/bin/env python3
"""FR-032 / HH-S-032. Ask for a checkpoint when a session ends.

A session's changes are the events it added to .work/todo.jsonl since the
commit it started from. Each ticket still in progress among them either has a
checkpoint from that session, or the check names it, marks it, and the ticket
and the next session show 'no checkpoint'.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "bin", "wiki-ticket")
sys.path.insert(0, BIN)
import checkpoint  # noqa: E402

SHA = "a" * 40
URL = "https://github.com/SpillwaveSolutions/harness-handoff/commit/" + SHA


def git(cwd, *args):
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return p.stdout.strip()


class Repo(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="worklog-session-check-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        shutil.copytree(os.path.join(ROOT, "bin"), os.path.join(self.dir, "bin"))
        os.makedirs(os.path.join(self.dir, ".work"))
        git(self.dir, "init", "-q")
        git(self.dir, "config", "user.email", "t@example.com")
        git(self.dir, "config", "user.name", "t")
        # A ticket that was already in progress before the session started.
        self.old = self.wl("add", "Older ticket", "--kind", "feature")
        self.wl("update", self.old, "--status", "in_progress")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-q", "-m", "base")
        self.base = git(self.dir, "rev-parse", "HEAD")

    def run_wl(self, *args, env=None):
        e = dict(os.environ)
        e["WORKLOG_NO_SESSION_WARN"] = "1"
        if env:
            e.update(env)
        return subprocess.run(
            [sys.executable, os.path.join(self.dir, "bin", "wiki-ticket", "worklog"),
             "--actor", "ada", *args],
            cwd=self.dir, capture_output=True, text=True, env=e)

    def wl(self, *args):
        p = self.run_wl(*args)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""

    def checkpoint(self, item):
        self.wl("checkpoint", item, "--next-action", "write the test",
                "--url", URL, "--sha", SHA, "--baseline-revision", SHA,
                "--baseline-command", "unit", "--baseline-result", "green")

    def show(self, item):
        p = self.run_wl("show", item)
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)


class TestSessionCheck(Repo):
    def test_a_changed_ticket_with_no_checkpoint_is_named_and_marked(self):
        self.wl("update", self.old, "--priority", "P0")
        p = self.run_wl("session-check", "--since", self.base, "--record")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn(self.old + " Older ticket: no checkpoint.", p.stdout)
        self.assertIn("The coordinator is told", p.stdout)
        item = self.show(self.old)
        self.assertTrue(item["checkpoint_words"].startswith(
            "no checkpoint: ask the coordinator"))
        self.assertIn("recorded no checkpoint", item["checkpoint_words"])
        self.assertIn("(ada)", item["checkpoint_words"])

    def test_a_checkpoint_from_the_session_is_named_and_not_asked_again(self):
        self.wl("update", self.old, "--priority", "P0")
        self.checkpoint(self.old)
        p = self.run_wl("session-check", "--since", self.base, "--record")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("has a checkpoint recorded in this session", p.stdout)
        self.assertNotIn("no checkpoint.", p.stdout)
        self.assertNotIn("checkpoint_missing", self.show(self.old))

    def test_a_ticket_the_session_did_not_touch_is_not_asked_about(self):
        p = self.run_wl("session-check", "--since", self.base)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("changed no ticket that is still in progress", p.stdout)

    def test_a_closed_or_todo_ticket_is_not_asked_about(self):
        new = self.wl("add", "Fresh todo", "--kind", "feature")
        self.wl("close", self.old)
        p = self.run_wl("session-check", "--since", self.base)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotIn(new, p.stdout)
        self.assertNotIn(self.old, p.stdout)

    def test_a_later_checkpoint_clears_the_mark(self):
        self.wl("update", self.old, "--priority", "P0")
        self.run_wl("session-check", "--since", self.base, "--record")
        self.checkpoint(self.old)
        item = self.show(self.old)
        self.assertNotIn("checkpoint_missing", item)
        self.assertNotIn("recorded no checkpoint", item["checkpoint_words"])

    def test_an_older_checkpoint_is_shown_after_the_mark(self):
        self.checkpoint(self.old)
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-q", "-m", "checkpointed")
        since = git(self.dir, "rev-parse", "HEAD")
        self.wl("update", self.old, "--priority", "P0")
        self.run_wl("session-check", "--since", since, "--record")
        words = self.show(self.old)["checkpoint_words"]
        self.assertTrue(words.startswith("no checkpoint from the last session:"))
        self.assertIn("The checkpoint below is older.", words)
        self.assertIn("Next action: write the test.", words)

    def test_recording_twice_writes_one_mark(self):
        self.wl("update", self.old, "--priority", "P0")
        self.run_wl("session-check", "--since", self.base, "--record")
        self.run_wl("session-check", "--since", self.base, "--record")
        with open(os.path.join(self.dir, ".work", "todo.jsonl")) as fh:
            marks = [l for l in fh if "checkpoint_missing" in l]
        self.assertEqual(len(marks), 1)

    def test_the_marks_alone_do_not_count_as_a_change(self):
        self.wl("update", self.old, "--priority", "P0")
        self.run_wl("session-check", "--since", self.base, "--record")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-q", "-m", "session one")
        since = git(self.dir, "rev-parse", "HEAD")
        p = self.run_wl("session-check", "--since", since)
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_session_falls_back_to_head_without_a_registry_entry(self):
        self.wl("update", self.old, "--priority", "P0")
        p = self.run_wl("session-check", "--session", "unknown-session")
        self.assertEqual(p.returncode, 1, p.stdout)
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-q", "-m", "committed")
        p = self.run_wl("session-check", "--session", "unknown-session")
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_session_uses_the_registry_base(self):
        sys_path = os.path.join(self.dir, "bin", "wiki-ticket")
        code = ("import sys; sys.path.insert(0, %r); import session; "
                "session.touch('S1', base_sha=%r)" % (sys_path, self.base))
        subprocess.run([sys.executable, "-c", code], cwd=self.dir, check=True)
        self.wl("update", self.old, "--priority", "P0")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-q", "-m", "committed in session")
        p = self.run_wl("session-check", "--session", "S1")
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertIn(self.old, p.stdout)


class TestHooks(Repo):
    def hook(self, name, payload):
        return subprocess.run(
            ["bash", os.path.join(ROOT, "hooks", name)], cwd=self.dir,
            input=json.dumps(payload), capture_output=True, text=True,
            env=dict(os.environ, WORKLOG_NO_SESSION_WARN="1"))

    def test_session_end_marks_and_session_start_tells_the_next_session(self):
        sys_path = os.path.join(self.dir, "bin", "wiki-ticket")
        code = ("import sys; sys.path.insert(0, %r); import session; "
                "session.touch('S2', base_sha=%r)" % (sys_path, self.base))
        subprocess.run([sys.executable, "-c", code], cwd=self.dir, check=True)
        self.wl("update", self.old, "--priority", "P0")
        p = self.hook("session-end.sh", {"session_id": "S2"})
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("no checkpoint.", p.stderr)
        self.assertIn("recorded no checkpoint",
                      self.show(self.old)["checkpoint_words"])
        p = self.hook("session-doctor.sh", {"session_id": "S3"})
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("no checkpoint from the last session on: " + self.old[:8],
                      p.stdout)

    def test_session_end_is_quiet_when_every_ticket_has_a_checkpoint(self):
        self.wl("update", self.old, "--priority", "P0")
        self.checkpoint(self.old)
        p = self.hook("session-end.sh", {"session_id": "S4"})
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertNotIn("no checkpoint.", p.stderr)


class TestWords(unittest.TestCase):
    def test_marks_only_event_is_ignored(self):
        ev = {"op": "update", "item": "X", "set": {checkpoint.MARKER: {}}}
        items = {"X": {"id": "X", "status": "in_progress"}}
        self.assertEqual(checkpoint.session_check([ev], items), ([], []))

    def test_unknown_item_is_skipped(self):
        ev = {"op": "update", "item": "Y", "set": {"priority": "P0"}}
        self.assertEqual(checkpoint.session_check([ev, "junk"], {}), ([], []))

    def test_missing_words_without_fields(self):
        words = checkpoint.missing_words({checkpoint.MARKER: {}})
        self.assertIn("an unknown time", words)
        self.assertIn("an unknown worker", words)
        self.assertEqual(checkpoint.missing_words({}), "")
        self.assertEqual(checkpoint.missing_words(None), "")


if __name__ == "__main__":
    unittest.main()
