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
            i=1
            while [ $i -le 30 ]; do echo "book line $i"; i=$((i+1)); done
            echo "the book did not open" >&2
            exit 3
            """)
        slow = textwrap.dedent("""\
            #!/bin/sh
            echo "starting the slow check"
            sleep 30
            """)
        for name, body in (("pass.sh", passing), ("book.sh", failing),
                           ("slow.sh", slow)):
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
                slow: sh checks/slow.sh
              timeouts:
                slow: 1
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
            ["build-and-open-the-book", "missing-script", "passes", "slow"])
        self.assertEqual(found["passes"], ["sh", "checks/pass.sh"])
        self.assertEqual(
            found["build-and-open-the-book"], ["sh", "checks/book.sh"])

    def test_a_ref_name_is_not_checked_out(self):
        before = self.worktrees()
        code, text = smoke_mod.rerun(self.dir, "HEAD", "passes",
                                     ["sh", "checks/pass.sh"])
        self.assertEqual(code, 1)
        self.assertIn("revision is not a full commit id: HEAD", text)
        self.assertEqual(self.worktrees(), before)
        self.assertFalse(os.path.exists(self.stamp))


    # -- #171: time limit and output tail ---------------------------------

    def test_a_failing_check_prints_the_tail_of_its_output(self):
        item = self.wl("add", "Resume the ticket")
        self.checkpoint(item, "build-and-open-the-book", "green")
        proc = self.run_wl("smoke", item)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("Exit code: 3", proc.stdout)
        self.assertIn("Last %d lines of output:" % smoke_mod.TAIL_LINES,
                      proc.stdout)
        self.assertIn("  book line 30", proc.stdout)
        self.assertIn("  the book did not open", proc.stdout)
        # Only the tail: the early lines are not printed.
        self.assertNotIn("book line 5\n", proc.stdout)

    def test_a_check_past_its_time_limit_is_red_and_says_so(self):
        item = self.wl("add", "Resume the ticket")
        self.checkpoint(item, "slow", "green")
        before = self.worktrees()
        proc = self.run_wl("smoke", item)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("baseline red: stop new work", proc.stdout)
        self.assertIn("Failing check: slow", proc.stdout)
        self.assertIn("Timed out: the check ran longer than 1 second and "
                      "was stopped.", proc.stdout)
        self.assertIn("  starting the slow check", proc.stdout)
        self.assertNotIn("Exit code", proc.stdout)
        self.assertEqual(self.worktrees(), before)

    def test_a_check_that_cannot_start_says_why(self):
        item = self.wl("add", "Resume the ticket")
        self.checkpoint(item, "missing-script", "green")
        proc = self.run_wl("smoke", item)
        self.assertIn("Could not start:", proc.stdout)

    def test_a_silent_failure_says_it_printed_nothing(self):
        code, text = smoke_mod.rerun(self.dir, self.sha, "quiet", ["false"])
        self.assertEqual(code, 1)
        self.assertIn("Exit code: 1", text)
        self.assertIn("The check printed nothing.", text)

    def test_a_one_line_failure_names_one_line(self):
        code, text = smoke_mod.rerun(
            self.dir, self.sha, "one", ["sh", "-c", "echo nope; exit 2"])
        self.assertEqual(code, 1)
        self.assertIn("Last line of output:\n  nope", text)

    def test_time_limits_come_from_config_with_a_default(self):
        path = os.path.join(self.dir, "cfg.yml")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(textwrap.dedent("""\
                handoff:
                  timeout: 120   # every check
                  checks:
                    a: true
                    b: true
                    c: true
                  timeouts:
                    a: 5
                    c: soon
                """))
        self.assertEqual(smoke_mod.load_timeout(path, "a"), 5)
        self.assertEqual(smoke_mod.load_timeout(path, "b"), 120)
        # A value that is not a positive number falls back.
        self.assertEqual(smoke_mod.load_timeout(path, "c"), 120)
        missing = os.path.join(self.dir, "none.yml")
        self.assertEqual(smoke_mod.load_timeout(missing, "a"),
                         smoke_mod.DEFAULT_TIMEOUT)
        self.assertEqual(smoke_mod.load_timeout(
            os.path.join(self.dir, ".work", "config.yml"), "passes"),
            smoke_mod.DEFAULT_TIMEOUT)

    # -- #169: one revision rule ------------------------------------------

    def test_checkpoint_and_smoke_share_one_revision_rule(self):
        import checkpoint
        self.assertIs(smoke_mod.is_full_revision, checkpoint.is_full_revision)
        samples = ["a" * 40, "A" * 40, "aB" * 20, "c" * 64, "C" * 64,
                   " %s " % ("d" * 40), "a" * 39, "a" * 41, "a" * 63,
                   "g" * 40, "HEAD", "", None, 7]
        for value in samples:
            accepted = checkpoint.is_full_revision(value)
            self.assertEqual(accepted,
                             smoke_mod.normalize_revision(value) is not None,
                             repr(value))
            try:
                checkpoint.build(
                    ["next"], [], URL + "x", value, value, "passes", "green",
                    "", None, "", "", "ada", "2026-01-01T00:00:00Z", "")
            except checkpoint.Refused:
                built = False
            else:
                built = True
            self.assertEqual(built, accepted, repr(value))

    def test_an_uppercase_baseline_revision_runs(self):
        item = self.wl("add", "Resume the ticket")
        upper = self.sha.upper()
        self.wl(
            "checkpoint", item,
            "--url", URL + self.sha, "--sha", upper,
            "--baseline-revision", upper,
            "--baseline-command", "passes",
            "--baseline-result", "green",
            "--next-action", "read the baseline")
        proc = self.run_wl("smoke", item)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("baseline green", proc.stdout)
        # Shown the way git prints it.
        self.assertIn("Revision: %s" % self.sha, proc.stdout)

    def test_a_64_hex_baseline_revision_runs_in_a_sha256_clone(self):
        repo = os.path.join(self.dir, "sha256")
        os.makedirs(repo)
        init = subprocess.run(
            ["git", "init", "-q", "--object-format=sha256", repo],
            capture_output=True, text=True)
        if init.returncode != 0:
            self.skipTest("git cannot make a sha256 repository")
        for args in (("config", "user.email", "t@example.com"),
                     ("config", "user.name", "t"),
                     ("commit", "-q", "--allow-empty", "-m", "one")):
            subprocess.run(["git", *args], cwd=repo, check=True,
                           capture_output=True)
        sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo,
                             capture_output=True, text=True).stdout.strip()
        self.assertEqual(len(sha), 64)
        import checkpoint
        self.assertTrue(checkpoint.is_full_revision(sha.upper()))
        code, text = smoke_mod.rerun(repo, sha.upper(), "ok", ["true"])
        self.assertEqual(code, 0, text)
        self.assertIn("Revision: %s" % sha, text)

    # -- #170: config reader parity ----------------------------------------

    PINNED = textwrap.dedent("""\
        version: 1
        checks:
          stray: echo no
        handoff:
          enabled: true   # a scalar beside the map
          checks:
            smoke: pytest -q   # trailing comment
            quoted: "sh -c 'exit 0'"
            single: 'make test'
            spaced:    python3 -m pytest -q tests
          timeouts:
            smoke: 30
        wiki:
          system: github-wiki
        """)
    PINNED_CHECKS = {
        "smoke": ["pytest", "-q"],
        "quoted": ["sh", "-c", "exit 0"],
        "single": ["make", "test"],
        "spaced": ["python3", "-m", "pytest", "-q", "tests"],
    }
    DOC_EXAMPLE = textwrap.dedent("""\
        # .work/config.yml
        handoff:
          checks:
            smoke: pytest -q
        """)

    def _write(self, name, text):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def test_the_handoff_reader_is_pinned(self):
        path = self._write("pinned.yml", self.PINNED)
        self.assertEqual(smoke_mod.load_checks(path), self.PINNED_CHECKS)
        self.assertEqual(smoke_mod.load_timeout(path, "smoke"), 30)
        doc = self._write("doc.yml", self.DOC_EXAMPLE)
        self.assertEqual(smoke_mod.load_checks(doc), {"smoke": ["pytest", "-q"]})
        self.assertEqual(smoke_mod.load_checks(
            os.path.join(self.dir, "absent.yml")), {})

    def test_the_handoff_reader_agrees_with_a_yaml_parser(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML is not installed")
        paths = [
            os.path.join(ROOT, ".work", "config.yml"),
            os.path.join(self.dir, ".work", "config.yml"),
            self._write("pinned.yml", self.PINNED),
            self._write("doc.yml", self.DOC_EXAMPLE),
        ]
        for path in paths:
            with open(path, encoding="utf-8") as fh:
                data = yaml.safe_load(fh) or {}
            checks = (data.get("handoff") or {}).get("checks") or {}
            expected = {str(k): shlex.split(str(v)) for k, v in checks.items()}
            self.assertEqual(smoke_mod.load_checks(path), expected, path)
            timeouts = (data.get("handoff") or {}).get("timeouts") or {}
            for name, secs in timeouts.items():
                self.assertEqual(smoke_mod.load_timeout(path, name), secs)

    # -- #172: record the result as the baseline ---------------------------

    def _latest(self, item):
        proc = self.run_wl("show", item)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        import json
        shown = json.loads(proc.stdout)
        return shown, shown["checkpoint_history"][-1]

    def test_record_appends_the_observed_baseline(self):
        item = self.wl("add", "Resume the ticket")
        self.checkpoint(item, "passes", "red")
        shown, typed = self._latest(item)
        self.assertIn("Baseline: red. Baseline source: typed by hand.",
                      shown["checkpoint_words"])
        proc = self.run_wl("smoke", item, "--record")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("Recorded baseline green on %s" % item, proc.stdout)
        shown, rec = self._latest(item)
        self.assertEqual(len(shown["checkpoint_history"]), 2)
        base = rec["baseline"]
        self.assertEqual(base["result"], "green")
        self.assertEqual(base["revision"], self.sha)
        self.assertEqual(base["command"], "passes")
        self.assertEqual(base["source"], "smoke")
        self.assertEqual(base["observed_by"], "ada")
        # Only the baseline changed.
        self.assertEqual(rec["next"], typed["next"])
        self.assertEqual(rec["revision"], typed["revision"])
        self.assertIn("Baseline: green. Baseline source: worklog smoke at %s."
                      % base["ran_at"], shown["checkpoint_words"])

    def test_record_keeps_a_red_result(self):
        item = self.wl("add", "Resume the ticket")
        self.checkpoint(item, "build-and-open-the-book", "green")
        proc = self.run_wl("smoke", item, "--record")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        shown, rec = self._latest(item)
        self.assertEqual(rec["baseline"]["result"], "red")
        self.assertEqual(rec["baseline"]["detail"], "exit code 3")
        self.assertIn("Baseline: red.", shown["checkpoint_words"])

    def test_record_writes_nothing_when_the_check_does_not_run(self):
        item = self.wl("add", "Resume the ticket")
        self.checkpoint(item, "touch %s" % self.stamp, "green")
        proc = self.run_wl("smoke", item, "--record")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertNotIn("Recorded baseline", proc.stdout)
        shown, _ = self._latest(item)
        self.assertEqual(len(shown["checkpoint_history"]), 1)

    def test_record_keeps_a_checkpoint_written_during_the_run(self):
        # The check itself writes a newer checkpoint, as a worker could
        # while a long check runs. --record builds on that one.
        item = self.wl("add", "Resume the ticket")
        writer = ("%s %s --actor bo checkpoint %s --url %s --sha %s "
                  "--baseline-revision %s --baseline-command writes "
                  "--baseline-result red --next-action newer"
                  % (sys.executable, self.wl_path, item, URL + self.sha,
                     self.sha, self.sha))
        cfg = os.path.join(self.dir, ".work", "config.yml")
        with open(cfg, encoding="utf-8") as fh:
            text = fh.read()
        text = text.replace("    slow: sh checks/slow.sh\n",
                            "    slow: sh checks/slow.sh\n"
                            "    writes: sh -c 'cd %s && %s'\n" % (self.dir, writer))
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write(text)
        self.checkpoint(item, "writes", "red")
        proc = self.run_wl("smoke", item, "--record")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        shown, rec = self._latest(item)
        self.assertEqual(len(shown["checkpoint_history"]), 3)
        self.assertEqual(rec["next"]["text"], "newer")
        self.assertEqual(rec["baseline"]["result"], "green")

    def test_without_record_nothing_is_written(self):
        item = self.wl("add", "Resume the ticket")
        self.checkpoint(item, "passes", "red")
        self.wl("smoke", item)
        shown, rec = self._latest(item)
        self.assertEqual(len(shown["checkpoint_history"]), 1)
        self.assertEqual(rec["baseline"]["result"], "red")


if __name__ == "__main__":
    unittest.main()
