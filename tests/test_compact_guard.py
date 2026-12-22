#!/usr/bin/env python3
"""compact_guard.py decides what a worklog-compact run does (#190, #201).

Tech council on PR 219: the guard must read the merged PR's branch from the
API (not the merge message), fail closed when the API fails, and never hold
back per-merge ticket sync when `compact` is missing from
triggers.pr-merge. `gh` is stubbed on PATH.
"""
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUARD = os.path.join(ROOT, "bin", "wiki-ticket", "compact_guard.py")
sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
import compact_guard  # noqa: E402

WITH_COMPACT = "triggers:\n  pr-merge:\n    - compact\n    - ticket-sync:close\n"
WITHOUT_COMPACT = "triggers:\n  pr-merge:\n    - ticket-sync:close\n"


class GuardCase(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="worklog-guard-")
        self.addCleanup(shutil.rmtree, self.d, True)
        os.makedirs(os.path.join(self.d, ".work"))
        os.makedirs(os.path.join(self.d, "stub"))
        self.out = os.path.join(self.d, "github_output")
        self.config(WITH_COMPACT)

    def config(self, text):
        with open(os.path.join(self.d, ".work", "config.yml"), "w") as fh:
            fh.write(text)

    def gh(self, body=..., exit_code=0):
        """Stub `gh api`: print body (a JSON-able value), exit with code."""
        path = os.path.join(self.d, "stub", "gh")
        with open(path, "w") as fh:
            fh.write("#!/bin/sh\n")
            if body is not ...:
                fh.write("cat <<'JSON'\n%s\nJSON\n" % json.dumps(body))
            fh.write("exit %d\n" % exit_code)
        os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)

    def run_guard(self, event="push"):
        env = dict(os.environ, EVENT=event, SHA="abc123",
                   GITHUB_REPOSITORY="o/r", GITHUB_OUTPUT=self.out,
                   PATH=os.path.join(self.d, "stub") + os.pathsep + os.environ["PATH"])
        p = subprocess.run([sys.executable, GUARD], cwd=self.d, env=env,
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        with open(self.out) as fh:
            got = dict(l.split("=", 1) for l in fh.read().split())
        return got, p.stdout

    @staticmethod
    def pr(ref, merged=True):
        return {"head": {"ref": ref}, "merged_at": "2026-12-22T00:00:00Z" if merged else None}


class TestDecide(GuardCase):
    def test_a_normal_merge_runs_and_compacts(self):
        self.gh([self.pr("claude/feature")])
        got, _ = self.run_guard()
        self.assertEqual(got, {"run": "true", "compact": "true"})

    def test_a_bot_pr_merge_is_skipped_whatever_the_message(self):
        for ref in ("chore/compact-1", "chore/derived-docs-2", "chore/post-merge-3"):
            self.gh([self.pr(ref)])
            got, out = self.run_guard()
            self.assertEqual(got, {"run": "false", "compact": "false"}, ref)
            self.assertIn("bot PR branch " + ref, out)
            os.remove(self.out)

    def test_an_api_failure_syncs_but_does_not_compact(self):
        """Council round 2 F3: ticket sync still runs; compaction waits."""
        self.gh(exit_code=1)
        got, out = self.run_guard()
        self.assertEqual(got, {"run": "true", "compact": "false"})
        self.assertIn("::warning::", out)

    def test_unparseable_api_output_also_fails_closed(self):
        path = os.path.join(self.d, "stub", "gh")
        with open(path, "w") as fh:
            fh.write("#!/bin/sh\necho not-json\n")
        os.chmod(path, 0o755)
        got, out = self.run_guard()
        self.assertEqual(got, {"run": "true", "compact": "false"})
        self.assertIn("::warning::", out)

    def test_a_non_list_or_null_entry_fails_closed(self):
        """Council round 2 F6."""
        for body in ({"message": "Not Found"}, [None], ["x"], None, "empty"):
            if body == "empty":
                self.gh()  # prints nothing, exits 0
            else:
                self.gh(body)  # None is JSON null
            got, out = self.run_guard()
            self.assertEqual(got, {"run": "true", "compact": "false"}, body)
            self.assertIn("::warning::", out)
            os.remove(self.out)

    def test_a_merged_pr_without_a_usable_branch_fails_closed(self):
        """Council round 3 F1: a bad head or ref is an API failure, not a
        crash that would also stop ticket sync."""
        merged = "2026-12-22T00:00:00Z"
        for pr in ({"head": {"ref": 123}, "merged_at": merged},
                   {"head": "x", "merged_at": merged},
                   {"head": None, "merged_at": merged},
                   {"head": {}, "merged_at": merged},
                   {"head": {"ref": ""}, "merged_at": merged},
                   {"merged_at": merged},
                   {},  # round 4 C1: no merged_at at all
                   {"head": {"ref": "feature/x"}, "merged_at": True},
                   {"head": {"ref": "feature/x"}, "merged_at": 1}):
            self.gh([pr])
            got, out = self.run_guard()
            self.assertEqual(got, {"run": "true", "compact": "false"}, pr)
            self.assertIn("::warning::", out)
            os.remove(self.out)

    def test_an_unreadable_config_syncs_but_does_not_compact(self):
        with open(os.path.join(self.d, ".work", "config.yml"), "wb") as fh:
            fh.write(b"triggers:\n  pr-merge: [compact]\n\xff\xfe\n")
        self.gh([self.pr("feature/x")])
        got, out = self.run_guard()
        self.assertEqual(got, {"run": "true", "compact": "false"})
        self.assertIn("::warning::could not read triggers", out)

    def test_a_filtered_compact_trigger_counts(self):
        """Council round 2 F4: `compact:filter` is `compact`."""
        self.config("triggers:\n  pr-merge:\n    - compact:nightly-too\n")
        self.gh([self.pr("claude/feature")])
        got, _ = self.run_guard()
        self.assertEqual(got, {"run": "true", "compact": "true"})

    def test_no_compact_trigger_still_runs_ticket_sync(self):
        """Council B1: without `compact` the job runs (ticket sync) and
        only compaction waits for the nightly run."""
        self.config(WITHOUT_COMPACT)
        self.gh([self.pr("claude/feature")])
        got, out = self.run_guard()
        self.assertEqual(got, {"run": "true", "compact": "false"})
        self.assertIn("::notice::", out)

    def test_a_direct_push_with_no_pr_runs(self):
        self.gh([])
        got, _ = self.run_guard()
        self.assertEqual(got, {"run": "true", "compact": "true"})

    def test_an_unmerged_associated_pr_is_not_the_merge(self):
        self.gh([self.pr("chore/compact-9", merged=False)])
        got, _ = self.run_guard()
        self.assertEqual(got, {"run": "true", "compact": "true"})

    def test_schedule_and_manual_runs_always_compact(self):
        self.config(WITHOUT_COMPACT)
        self.gh(exit_code=1)  # never called
        for event in ("schedule", "workflow_dispatch"):
            got, _ = self.run_guard(event)
            self.assertEqual(got, {"run": "true", "compact": "true"}, event)
            os.remove(self.out)


class TestMergedHeadInProcess(unittest.TestCase):
    """Direct calls, for the branches a subprocess run cannot reach."""

    def test_missing_gh_is_an_api_failure(self):
        empty = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, empty, True)
        with mock.patch.dict(os.environ, {"PATH": empty}):
            self.assertIsNone(compact_guard.merged_head("o/r", "abc"))

    def test_main_without_github_output_prints_only(self):
        env = {k: v for k, v in os.environ.items() if k != "GITHUB_OUTPUT"}
        p = subprocess.run([sys.executable, GUARD], env=dict(env, EVENT="schedule"),
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0)
        self.assertIn("run=true\ncompact=true", p.stdout)


if __name__ == "__main__":
    unittest.main()
