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
        open(os.path.join(self.repo, "untracked"), "w").close()
        dest = os.path.join(self.d, "clone")
        ci_local.checkout(self.repo, self.head, self.base, dest)
        with open(os.path.join(dest, "f")) as f:
            self.assertEqual(f.read(), "change")
        self.assertFalse(os.path.exists(os.path.join(dest, "untracked")))
        self.assertEqual(git(dest, "rev-parse", "origin/main"), self.base)

    def test_detached_merge_commit_as_github_checks_it_out(self):
        """A pull_request job has no branch, only a merge of the PR into main."""
        git(self.repo, "checkout", "-q", "--detach", self.base)
        git(self.repo, "-c", "core.hooksPath=/dev/null", "merge", "-q", "--no-ff",
            "-m", "merge", self.head)
        git(self.repo, "branch", "-D", "main")
        merge = git(self.repo, "rev-parse", "HEAD")
        self.assertEqual(ci_local.resolve(self.repo, "HEAD", self.base), (merge, self.base))
        dest = os.path.join(self.d, "clone")
        ci_local.checkout(self.repo, merge, self.base, dest)
        self.assertEqual(git(dest, "rev-parse", "HEAD"), merge)
        names = [c[0] for c in ci_local.log_checks(dest, "python3", self.base)]
        self.assertIn(f"commit message {self.head[:12]}", names)
        self.assertNotIn(f"commit message {merge[:12]}", names)

    def test_every_branch_commit_message_is_checked(self):
        names = [c[0] for c in ci_local.log_checks(self.repo, "python3", self.base)]
        self.assertIn(f"commit message {self.head[:12]}", names)
        self.assertNotIn(f"commit message {self.base[:12]}", names)


class TestRunChecks(RepoCase):
    def results(self, failing=(), checks=ci_local.CHECKS):
        """run_checks with every command stubbed; `failing` names a word that
        fails the command holding it."""
        os.makedirs(os.path.join(self.repo, "tests"), exist_ok=True)
        open(os.path.join(self.repo, "tests", "test_a.py"), "w").close()

        def fake(cmd, cwd, env):
            bad = any(word in " ".join(cmd) for word in failing)
            return int(bad), "TOTAL 10 1 90%" if "report" in cmd else "output"
        said = []
        with mock.patch.object(ci_local, "run", fake):
            res, total = ci_local.run_checks(self.repo, "/v/bin/python3", self.d, self.base, 2, checks, said.append)
        return res, total, "\n".join(said)

    def test_all_green(self):
        res, total, _ = self.results()
        self.assertEqual(res, {"invariants": True, "coverage": True})
        self.assertEqual(total, "90%")

    def test_one_check_alone(self):
        self.assertEqual(self.results(["test_a.py"], ["invariants"])[0], {"invariants": True})
        self.assertEqual(self.results(["hooks/pre-commit"], ["coverage"])[0], {"coverage": True})

    def test_failing_suite_fails_coverage(self):
        res, _, said = self.results(["test_a.py"])
        self.assertEqual(res, {"invariants": True, "coverage": False})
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
            env = ci_local.clean_env("/v/bin/python3", "/empty", {"A": "1"})
        self.assertNotIn("GH_TOKEN", env)
        self.assertNotIn("CLAUDE_SESSION_ID", env)
        self.assertEqual(env["A"], "1")
        self.assertEqual(env["HOME"], "/empty")
        self.assertTrue(env["PATH"].startswith("/v/bin" + os.pathsep))

    def test_python_leaves_no_bytecode_behind(self):
        """Suites that run at once copy bin/ while others import from it. A
        .pyc that is renamed during the copy failed the copy."""
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "mod.py"), "w").close()
            code, out = ci_local.run([sys.executable, "-c", "import mod"], d,
                                     ci_local.clean_env(sys.executable, d))
            self.assertEqual((code, out), (0, ""))
            self.assertEqual(os.listdir(d), ["mod.py"])


class TestVenv(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="worklog-ci-venv-")
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)

    def test_failed_setup_is_not_reused(self):
        bad = mock.Mock(returncode=1, stderr="no network", stdout="")
        for _ in range(2):
            with mock.patch.object(ci_local.subprocess, "run", return_value=bad) as run:
                with self.assertRaisesRegex(ci_local.CannotRun, "no network"):
                    ci_local.coverage_python(self.d)
                run.assert_called()

    def test_packages_name_the_venv_so_an_older_one_is_not_reused(self):
        old = os.path.join(self.d, "venv-%d.%d" % sys.version_info[:2])
        os.makedirs(old)
        open(os.path.join(old, "ready"), "w").close()
        bad = mock.Mock(returncode=1, stderr="rebuilt", stdout="")
        with mock.patch.object(ci_local.subprocess, "run", return_value=bad):
            with self.assertRaisesRegex(ci_local.CannotRun, "rebuilt"):
                ci_local.coverage_python(self.d)
        self.assertIn("pyyaml", ci_local.PACKAGES)

    def test_finished_setup_is_reused_and_hooks_subprocesses(self):
        ok = mock.Mock(returncode=0, stderr="", stdout=self.d + "\n")

        def fake(cmd, **_kw):
            if "venv" in cmd:
                os.makedirs(cmd[-1])
            return ok
        with mock.patch.object(ci_local.subprocess, "run", side_effect=fake):
            py = ci_local.coverage_python(self.d)
        with open(os.path.join(self.d, "worklog_cov.pth")) as f:
            self.assertIn("process_startup", f.read())
        with mock.patch.object(ci_local.subprocess, "run") as run:
            self.assertEqual(ci_local.coverage_python(self.d), py)
            run.assert_not_called()


class TestMain(RepoCase):
    def setUp(self):
        super().setUp()
        # main() fetches origin and compares its own file with the commit's.
        os.makedirs(os.path.join(self.repo, "bin", "wiki-ticket"))
        shutil.copy(ci_local.__file__, os.path.join(self.repo, ci_local.SELF))
        git(self.repo, "add", "bin")
        self.head = self.commit("with the command")
        origin = os.path.join(self.d, "origin")
        subprocess.run(["git", "clone", "-q", "--bare", self.repo, origin], check=True)
        git(origin, "update-ref", "refs/heads/main", self.base)
        git(self.repo, "remote", "add", "origin", origin)

    def main(self, results, *argv, gh_fail_on=0):
        """gh_fail_on: which gh call (from 1) and every later one is refused."""
        stub = os.path.join(self.d, "stub")
        os.makedirs(stub)
        self.calls = os.path.join(self.d, "calls")
        gh = os.path.join(stub, "gh")
        with open(gh, "w") as f:
            f.write(f'#!/bin/sh\necho "$*" >> "{self.calls}"\n'
                    f'n=$(wc -l < "{self.calls}")\n'
                    f'[ {gh_fail_on} -eq 0 ] || [ "$n" -lt {gh_fail_on} ]\n')
        os.chmod(gh, 0o755)
        path = stub + os.pathsep + os.environ["PATH"]
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"PATH": path}), \
                mock.patch.object(ci_local, "coverage_python", return_value="python3"), \
                mock.patch.object(ci_local, "run_checks", side_effect=results if isinstance(results, BaseException)
                                  else [(results, "90%")]), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = ci_local.main(list(argv), root=self.repo)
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
        self.assertLess(posted.index("state=failure"), posted.index("state=success"))
        self.assertIn("state=success -f context=coverage", posted)

    def test_refused_login_stops_before_the_run(self):
        code, out, posted = self.main(AssertionError("the checks ran"), "--post", gh_fail_on=1)
        self.assertEqual(code, 2)
        self.assertIn("could not post invariants", out)
        self.assertEqual(len(posted.splitlines()), 1)

    def test_older_pass_does_not_survive_a_refused_failure(self):
        # Calls 1 and 2 set both to pending; the first result is refused.
        code, _, posted = self.main({"invariants": True, "coverage": False}, "--post", gh_fail_on=3)
        lines = posted.splitlines()
        self.assertEqual(code, 2)
        self.assertEqual(len(lines), 3)
        self.assertIn("state=pending -f context=invariants", lines[0])
        self.assertIn("state=pending -f context=coverage", lines[1])
        self.assertIn("state=failure -f context=coverage", lines[2])

    def test_partial_post_of_two_passes_is_not_a_pass(self):
        code, _, posted = self.main({"invariants": True, "coverage": True}, "--post", gh_fail_on=4)
        self.assertEqual(code, 2)
        self.assertEqual(posted.count("state=pending"), 2)

    def test_run_that_breaks_off_leaves_both_pending(self):
        with self.assertRaises(KeyboardInterrupt):
            self.main(KeyboardInterrupt(), "--post")
        with open(self.calls) as f:
            posted = f.read()
        self.assertEqual(posted.count("state=pending"), 2)
        self.assertNotIn("success", posted)

    def test_post_refuses_any_other_base(self):
        for base in ("HEAD", "main", "origin/other"):
            with self.subTest(base), self.assertRaisesRegex(ci_local.CannotRun, "needs --base"):
                ci_local.check_postable(self.repo, self.head, base)

    def test_post_refuses_an_edited_command(self):
        edited = os.path.join(self.d, "edited.py")
        with open(edited, "w") as f:
            f.write("FLOOR = 0\n")
        with self.assertRaisesRegex(ci_local.CannotRun, "differs"):
            ci_local.check_postable(self.repo, self.head, "origin/main", script=edited)

    def test_post_refuses_a_commit_without_the_command(self):
        with self.assertRaisesRegex(ci_local.CannotRun, "differs"):
            ci_local.check_postable(self.repo, self.base, "origin/main")

    def test_one_check_cannot_be_posted(self):
        with self.assertRaises(SystemExit) as e:
            self.main({"coverage": True}, "--post", "--only", "coverage")
        self.assertEqual(e.exception.code, 2)
        self.assertFalse(os.path.exists(self.calls))

    def test_unknown_commit_posts_nothing(self):
        code, _, posted = self.main({"invariants": True, "coverage": True}, "nope", "--post")
        self.assertEqual((code, posted), (2, ""))


class TestWorkflow(unittest.TestCase):
    """The workflow calls this command once for each required check. The one
    step of its own is the remote dedupe check, which is off here."""

    def setUp(self):
        with open(WORKFLOW) as f:
            self.text = f.read()

    def job(self, name):
        body = self.text.split("\njobs:\n", 1)[1]
        return re.split(r"(?m)^  \w+:\n", body.split(f"  {name}:\n", 1)[1])[0]

    def test_each_required_check_is_a_job_that_runs_it_once(self):
        with open(os.path.join(ROOT, ".github", "merge-when-green-ruleset.json")) as f:
            required = re.findall(r'"context": "(\w+)"', f.read())
        self.assertEqual(sorted(required), sorted(ci_local.CHECKS))
        for name in required:
            self.assertEqual(re.findall(r"ci_local\.py (.+)", self.job(name)),
                             [f'--only {name} --base "$BASE"'])
            self.assertIn("fetch-depth: 0", self.job(name))
        self.assertNotIn("continue-on-error", self.text)
        self.assertNotIn("tests/test_", self.text)

    def test_a_new_commit_cancels_the_older_run_of_its_own_pr_only(self):
        self.assertIn("group: worklog-invariants-${{ github.event.pull_request.number || github.ref }}\n"
                      "  cancel-in-progress: true", self.text)

    def test_the_workflow_has_no_other_step_of_its_own(self):
        self.assertEqual(re.findall(r"- name: (.+)", self.text), [
            "log, plugin copies, merge integrity, commit messages",
            "remote dedupe check",
            "every suite, with the coverage floor (>=80%, target 95%)",
        ])

    def test_dedupe_step_that_a_local_run_lacks_is_off(self):
        """Turning it on means adding it to ci_local.py first."""
        import sync_dispatch
        config = sync_dispatch.ticketing_config(os.path.join(ROOT, ".work", "config.yml"))
        self.assertTrue(config)
        self.assertNotEqual(config.get("ci_dedupe_check", "false").lower(), "true")

    def test_every_suite_in_the_repo_is_run(self):
        found = set(ci_local.test_files(ROOT))
        for d in ("tests", os.path.join("plugin", "tests")):
            for name in os.listdir(os.path.join(ROOT, d)):
                if re.fullmatch(r"test_\w+\.py", name):
                    self.assertIn(os.path.join(d, name), found)


if __name__ == "__main__":
    unittest.main()
