#!/usr/bin/env python3
"""ci_local.py runs the invariants and coverage checks on this machine.

The tests use throwaway repos and a stubbed `gh`. The full run over this
repo's own suites is the command itself, so it is not repeated here.
"""
import contextlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
import ci_local  # noqa: E402

WORKFLOW = os.path.join(ROOT, ".github", "workflows", "worklog.yml")


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.com",
                           *args], check=True, capture_output=True, text=True).stdout.strip()


class RepoCase(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="worklog-ci-local-")
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)
        self.repo = os.path.join(self.d, "repo")
        subprocess.run(["git", "init", "-q", "-b", "main", self.repo], check=True)
        self.base = self.commit("base")
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.base)
        self.head = self.commit("change")

    def commit(self, text):
        with open(os.path.join(self.repo, "f"), "w") as f:
            f.write(text)
        git(self.repo, "add", "f")
        git(self.repo, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", text)
        return git(self.repo, "rev-parse", "HEAD")


class TestCommit(RepoCase):
    def test_branch_that_contains_main_is_accepted(self):
        self.assertEqual(ci_local.resolve(self.repo, "HEAD", "origin/main"),
                         (self.head, self.base))

    def test_branch_behind_main_is_refused(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.head)
        with self.assertRaisesRegex(ci_local.CannotRun, "does not contain origin/main"):
            ci_local.resolve(self.repo, self.base, "origin/main")

    def test_uncommitted_edits_are_not_tested(self):
        with open(os.path.join(self.repo, "f"), "w") as f:
            f.write("dirty")
        dest = os.path.join(self.d, "clone")
        ci_local.checkout(self.repo, self.head, self.base, dest)
        with open(os.path.join(dest, "f")) as f:
            self.assertEqual(f.read(), "change")
        self.assertEqual(git(dest, "rev-parse", "origin/main"), self.base)

    def test_every_branch_commit_message_is_checked(self):
        names = [c[0] for c in ci_local.log_checks(self.repo, "python3", self.base)]
        self.assertIn(f"commit message {self.head[:12]}", names)
        self.assertNotIn(f"commit message {self.base[:12]}", names)


class TestRunChecks(RepoCase):
    def results(self, failing=()):
        """run_checks with every command stubbed; `failing` names a word that
        fails the command holding it."""
        os.makedirs(os.path.join(self.repo, "tests"))
        open(os.path.join(self.repo, "tests", "test_a.py"), "w").close()

        def fake(cmd, cwd, env):
            bad = any(word in " ".join(cmd) for word in failing)
            return int(bad), "TOTAL 10 1 90%" if "report" in cmd else "output"
        said = []
        with mock.patch.object(ci_local, "run", fake):
            res, total = ci_local.run_checks(self.repo, "/v/bin/python3", self.base, 2, said.append)
        return res, total, "\n".join(said)

    def test_all_green(self):
        res, total, _ = self.results()
        self.assertEqual(res, {"invariants": True, "coverage": True})
        self.assertEqual(total, "90%")

    def test_failing_suite_fails_both_checks(self):
        res, _, said = self.results(["test_a.py"])
        self.assertEqual(res, {"invariants": False, "coverage": False})
        self.assertIn("FAIL tests/test_a.py", said)

    def test_failing_hook_fails_invariants_only(self):
        res, _, _ = self.results(["hooks/pre-commit"])
        self.assertEqual(res, {"invariants": False, "coverage": True})

    def test_low_coverage_fails_coverage_only(self):
        res, _, _ = self.results(["--fail-under"])
        self.assertEqual(res, {"invariants": True, "coverage": False})


class TestEnv(unittest.TestCase):
    def test_tokens_and_session_variables_are_dropped(self):
        with mock.patch.dict(os.environ, {"GH_TOKEN": "x", "CLAUDE_SESSION_ID": "y"}):
            env = ci_local.clean_env("/v/bin/python3", {"A": "1"})
        self.assertNotIn("GH_TOKEN", env)
        self.assertNotIn("CLAUDE_SESSION_ID", env)
        self.assertEqual(env["A"], "1")
        self.assertTrue(env["PATH"].startswith("/v/bin" + os.pathsep))


class TestMain(RepoCase):
    def main(self, results, *argv, gh_exit=0):
        stub = os.path.join(self.d, "stub")
        os.makedirs(stub)
        self.calls = os.path.join(self.d, "calls")
        gh = os.path.join(stub, "gh")
        with open(gh, "w") as f:
            f.write(f'#!/bin/sh\necho "$*" >> "{self.calls}"\nexit {gh_exit}\n')
        os.chmod(gh, 0o755)
        path = stub + os.pathsep + os.environ["PATH"]
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"PATH": path}), \
                mock.patch.object(ci_local, "coverage_python", return_value="python3"), \
                mock.patch.object(ci_local, "run_checks", return_value=(results, "90%")), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = ci_local.main(["--base", "refs/remotes/origin/main", *argv], root=self.repo)
        posted = ""
        if os.path.exists(self.calls):
            with open(self.calls) as f:
                posted = f.read()
        return code, out.getvalue(), posted

    def test_nothing_is_posted_without_the_flag(self):
        code, _, posted = self.main({"invariants": True, "coverage": True})
        self.assertEqual((code, posted), (0, ""))

    def test_pass_is_posted_on_the_tested_commit(self):
        code, _, posted = self.main({"invariants": True, "coverage": True}, "--post")
        self.assertEqual(code, 0)
        self.assertEqual(posted.count(f"statuses/{self.head} -f state=success"), 2)
        self.assertIn("context=invariants", posted)
        self.assertIn("context=coverage", posted)

    def test_failure_is_posted_as_failure(self):
        code, _, posted = self.main({"invariants": False, "coverage": True}, "--post")
        self.assertEqual(code, 1)
        self.assertIn("state=failure -f context=invariants", posted)
        self.assertIn("state=success -f context=coverage", posted)

    def test_refused_post_is_not_a_pass(self):
        code, out, _ = self.main({"invariants": True, "coverage": True}, "--post", gh_exit=1)
        self.assertEqual(code, 2)
        self.assertIn("could not post invariants", out)

    def test_unknown_commit_posts_nothing(self):
        code, _, posted = self.main({"invariants": True, "coverage": True}, "nope", "--post")
        self.assertEqual((code, posted), (2, ""))


class TestMatchesWorkflow(unittest.TestCase):
    """The workflow comes back when the budget does; until then a step added
    to it must be added here as well."""

    def setUp(self):
        with open(WORKFLOW) as f:
            self.text = f.read()

    def test_every_suite_in_the_workflow_runs_locally(self):
        named = set(re.findall(r"python3 ((?:tests|plugin/tests)/test_\w+\.py)", self.text))
        self.assertTrue(named)
        self.assertEqual(named - set(ci_local.test_files(ROOT)), set())

    def test_every_step_in_the_workflow_is_known(self):
        self.assertEqual(re.findall(r"- name: (.+)", self.text), [
            "log invariants",
            "plugin copies match their sources",
            "merge integrity (resurrection + duplicate ownership)",
            "remote dedupe check",  # off in this repo, checked below
            "commit messages reference a worklog item or ticket",
            "tests",
            "integration tests",
            "install coverage + subprocess hook",
            "coverage gate (>=80%, target 95%)",
        ])

    def test_skipped_dedupe_step_is_off_here(self):
        import sync_dispatch
        with mock.patch.object(os, "getcwd", return_value=ROOT):
            self.assertNotEqual(str(sync_dispatch.ticketing_config().get("ci_dedupe_check", "false")).lower(), "true")

    def test_coverage_floor_matches(self):
        self.assertIn(f"--fail-under={ci_local.FLOOR}", self.text)


if __name__ == "__main__":
    unittest.main()
