#!/usr/bin/env python3
"""HH-S-008 / #11. Re-run the recorded smoke check at the baseline revision.

The checkpoint names the check. The command is the argv `.work/config.yml`
defines under handoff.checks. The checkpoint text is never executed.
The run uses a detached worktree at the recorded revision and removes it.
A revision that is not in this clone is refused without fetching.
`worklog show` does not run the check.
"""
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "https://github.com/SpillwaveSolutions/harness-handoff/commit/"
sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
import smoke as smoke_mod  # noqa: E402


class SmokeCheck(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="worklog-smoke-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        shutil.copytree(os.path.join(ROOT, "bin"), os.path.join(self.dir, "bin"))
        os.makedirs(os.path.join(self.dir, ".work"))
        os.makedirs(os.path.join(self.dir, "checks"))
        self.wl_path = os.path.join(self.dir, "bin", "wiki-ticket", "worklog")
        self.stamp = os.path.join(self.dir, "smoke-stamp")
        self._write_scripts()
        self._write_config()
        self._git("init", "-q", "-b", "main")
        self._git("config", "user.email", "test@example.com")
        self._git("config", "user.name", "test")
        self._git("add", "checks")
        self._git("commit", "-q", "-m", "checks")
        self.sha = self._git("rev-parse", "HEAD").stdout.strip()
        self.real_git = shutil.which("git")

    def _write_scripts(self):
        passing = textwrap.dedent("""\
            #!/bin/sh
            if [ -n "$SMOKE_STAMP" ]; then
              printf 'pass\\n' >> "$SMOKE_STAMP"
            fi
            exit 0
            """)
        failing = textwrap.dedent("""\
            #!/bin/sh
            if [ -n "$SMOKE_STAMP" ]; then
              printf 'book\\n' >> "$SMOKE_STAMP"
            fi
            exit 1
            """)
        for name, body in (("pass.sh", passing), ("book.sh", failing)):
            path = os.path.join(self.dir, "checks", name)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
            os.chmod(path, 0o755)

    def _write_config(self):
        # A checks map outside handoff must not become runnable.
        text = textwrap.dedent("""\
            checks:
              passes: sh checks/pass.sh
            handoff:
              enabled: true
              checks:
                passes: sh checks/pass.sh
                build-and-open-the-book: sh checks/book.sh
                missing-script: checks/missing.sh
            other:
              checks:
                passes: sh checks/book.sh
            """)
        with open(os.path.join(self.dir, ".work", "config.yml"),
                  "w", encoding="utf-8") as fh:
            fh.write(text)

    def _git(self, *args, env=None):
        base = dict(os.environ)
        if env:
            base.update(env)
        return subprocess.run(
            ["git", *args], cwd=self.dir, capture_output=True, text=True,
            env=base, check=False)

    def run_wl(self, *args, env=None):
        base = dict(os.environ)
        base["WORKLOG_NO_SESSION_WARN"] = "1"
        base["SMOKE_STAMP"] = self.stamp
        if env:
            base.update(env)
        return subprocess.run(
            [sys.executable, self.wl_path, "--actor", "ada", *args],
            cwd=self.dir, capture_output=True, text=True, env=base)

    def wl(self, *args, env=None):
        proc = self.run_wl(*args, env=env)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc.stdout.strip()

    def checkpoint(self, item, command, result):
        self.wl(
            "checkpoint", item,
            "--url", URL + self.sha, "--sha", self.sha,
            "--baseline-revision", self.sha,
            "--baseline-command", command,
            "--baseline-result", result,
            "--next-action", "read the baseline")

    def worktrees(self):
        proc = self._git("worktree", "list")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return [line for line in proc.stdout.splitlines() if line.strip()]

    def test_a_passing_check_reports_baseline_green_and_the_revision(self):
        item = self.wl("add", "Resume the ticket")
        # The recorded result is red. The re-run is what the worker sees.
        self.checkpoint(item, "passes", "red")
        before = self.worktrees()
        proc = self.run_wl("smoke", item)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("baseline green", proc.stdout)
        self.assertIn("Revision: %s" % self.sha, proc.stdout)
        self.assertIn("Check: passes", proc.stdout)
        self.assertNotIn("baseline red", proc.stdout)
        self.assertNotIn("Next action", proc.stdout)
        self.assertEqual(self.worktrees(), before)
        with open(self.stamp, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "pass\n")

    def test_a_failing_check_reports_baseline_red_and_the_check(self):
        item = self.wl("add", "Resume the ticket")
        # The recorded result is green. The re-run fails.
        self.checkpoint(item, "build-and-open-the-book", "green")
        before = self.worktrees()
        proc = self.run_wl("smoke", item)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("baseline red: stop new work", proc.stdout)
        self.assertIn("Revision: %s" % self.sha, proc.stdout)
        self.assertIn("Failing check: build-and-open-the-book", proc.stdout)
        self.assertNotIn("baseline green", proc.stdout)
        self.assertNotIn("Next action", proc.stdout)
        self.assertEqual(self.worktrees(), before)
        with open(self.stamp, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "book\n")

    def test_show_does_not_run_the_smoke_check(self):
        item = self.wl("add", "Resume the ticket")
        self.checkpoint(item, "passes", "green")
        proc = self.run_wl("show", item)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertFalse(os.path.exists(self.stamp))
        self.assertNotIn("baseline green", proc.stdout)
        self.assertEqual(len(self.worktrees()), 1)

    def test_unknown_check_text_is_not_executed(self):
        item = self.wl("add", "Resume the ticket")
        self.checkpoint(item, "touch %s" % self.stamp, "green")
        before = self.worktrees()
        proc = self.run_wl("smoke", item)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("unknown check: touch %s" % self.stamp, proc.stdout)
        self.assertFalse(os.path.exists(self.stamp))
        self.assertEqual(self.worktrees(), before)
        self.assertNotIn("baseline green", proc.stdout)
        self.assertNotIn("baseline red", proc.stdout)

    def test_a_missing_revision_is_refused_without_fetching(self):
        item = self.wl("add", "Resume the ticket")
        missing = "b" * 40
        self.wl(
            "checkpoint", item,
            "--url", URL + missing, "--sha", missing,
            "--baseline-revision", missing,
            "--baseline-command", "passes",
            "--baseline-result", "green",
            "--next-action", "read the baseline")
        log = os.path.join(self.dir, "git-args")
        wrapper = os.path.join(self.dir, "git")
        with open(wrapper, "w", encoding="utf-8") as fh:
            fh.write(textwrap.dedent("""\
                #!/bin/sh
                printf '%%s\\n' "$*" >> %s
                if [ "$1" = "fetch" ] || [ "$1" = "pull" ] || [ "$1" = "ls-remote" ]; then
                  printf 'network\\n' >> %s
                  exit 99
                fi
                exec %s "$@"
                """) % (shlex.quote(log), shlex.quote(log),
                        shlex.quote(self.real_git)))
        os.chmod(wrapper, 0o755)
        bindir = os.path.join(self.dir, "bin-wrap")
        os.makedirs(bindir)
        os.symlink(wrapper, os.path.join(bindir, "git"))
        proc = self.run_wl(
            "smoke", item, env={"PATH": bindir + os.pathsep + os.environ["PATH"]})
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("revision is not in this clone: %s" % missing, proc.stdout)
        self.assertFalse(os.path.exists(self.stamp))
        self.assertEqual(len(self.worktrees()), 1)
        with open(log, encoding="utf-8") as fh:
            recorded = fh.read()
        self.assertNotIn("network", recorded)
        self.assertNotIn("fetch", recorded.split()[0] if recorded else "")

    def test_a_check_that_cannot_start_is_baseline_red(self):
        item = self.wl("add", "Resume the ticket")
        self.checkpoint(item, "missing-script", "green")
        before = self.worktrees()
        proc = self.run_wl("smoke", item)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("baseline red: stop new work", proc.stdout)
        self.assertIn("Failing check: missing-script", proc.stdout)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertEqual(self.worktrees(), before)

    def test_an_empty_ticket_names_no_checkpoint(self):
        item = self.wl("add", "Resume the ticket")
        proc = self.run_wl("smoke", item)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout.strip(), "no checkpoint: ask the coordinator")
        self.assertFalse(os.path.exists(self.stamp))
        self.assertEqual(len(self.worktrees()), 1)

    def test_checks_outside_handoff_are_not_defined(self):
        path = os.path.join(self.dir, ".work", "config.yml")
        found = smoke_mod.load_checks(path)
        self.assertEqual(
            sorted(found),
            ["build-and-open-the-book", "missing-script", "passes"])
        self.assertEqual(found["passes"], ["sh", "checks/pass.sh"])
        self.assertEqual(
            found["build-and-open-the-book"], ["sh", "checks/book.sh"])

    def test_a_ref_name_is_not_checked_out(self):
        before = self.worktrees()
        code, text = smoke_mod.rerun(self.dir, "HEAD", "passes",
                                     ["sh", "checks/pass.sh"])
        self.assertEqual(code, 1)
        self.assertIn("revision is not in this clone: HEAD", text)
        self.assertEqual(self.worktrees(), before)
        self.assertFalse(os.path.exists(self.stamp))


if __name__ == "__main__":
    unittest.main()
