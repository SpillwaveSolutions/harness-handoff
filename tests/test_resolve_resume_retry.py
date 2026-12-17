#!/usr/bin/env python3
"""#178. Resolving a Resume here conflict writes three things: a checkpoint
with the chosen next action, the choice in .work/sync-state.json, and the
update that keeps the other text as a note and closes the conflict.

A failure between any two of them must leave the conflict open, with no
note recorded, so the same resolve can run again. The retry must complete
without writing a second checkpoint or a second update.
"""
import json
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_dispatch as _td  # noqa: E402
from test_dispatch import HOLDER, REASON, Sandbox  # noqa: E402

# Borrow the helpers without binding the TestCase in this module, where
# pytest would collect and run it a second time.

# Loads the CLI as a module, breaks one write, then runs `worklog resolve`.
INJECT = r"""
import importlib.machinery, importlib.util, sys
sys.path.insert(0, "bin/wiki-ticket")
loader = importlib.machinery.SourceFileLoader(
    "worklog_cli", "bin/wiki-ticket/worklog")
spec = importlib.util.spec_from_loader("worklog_cli", loader)
mod = importlib.util.module_from_spec(spec)
loader.exec_module(mod)
point = sys.argv[1]

def boom(*_a, **_k):
    raise OSError("injected failure at " + point)

if point == "state":
    mod._remember_resume_choice = boom
else:
    real = mod.append
    def append(ev):
        if ev.get("op") == point:
            boom()
        real(ev)
    mod.append = append
args = mod.p.parse_args(sys.argv[2:])
args.fn(args)
"""


class TestResolveRetry(Sandbox):
    _checkpoint = _td.TestResolveResumeConflict._checkpoint
    _block = _td.TestResolveResumeConflict._block
    _both_sides = _td.TestResolveResumeConflict._both_sides
    _updates = _td.TestResolveResumeConflict._updates
    _resolve = _td.TestResolveResumeConflict._resolve

    def _inject(self, point, item):
        return subprocess.run(
            [sys.executable, "-c", INJECT, point,
             "--actor", HOLDER, "resolve", item, "--field", "resume_here",
             "--take", "remote", "--reason", REASON],
            cwd=self.dir, capture_output=True, text=True, env=self.env)

    def _ops(self, item):
        return [e["op"] for e in self.log_events() if e["item"] == item]

    def _choice(self, item):
        path = os.path.join(self.dir, ".work", "sync-state.json")
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)["items"][item].get("resume_here_choice")

    def _fail_then_retry(self, point):
        item, key, _remote = self._both_sides()
        before = self._ops(item)
        failed = self._inject(point, item)
        self.assertNotEqual(failed.returncode, 0, failed.stdout)
        self.assertIn("injected failure at " + point, failed.stderr)
        # The log stays consistent: the conflict is open, no note is
        # recorded, and the old next action is not paired with a note.
        shown = self.show(item)
        self.assertTrue(shown.get("_conflicts"))
        self.assertFalse(shown.get("resume_here_notes"))
        self.assertNotIn("update", self._ops(item)[len(before):])
        # The retry completes and writes each event once.
        out = self._resolve(item, "remote")
        self.assertIn("Resume here resolved by %s" % HOLDER, out)
        added = self._ops(item)[len(before):]
        self.assertEqual(sorted(added), ["checkpoint", "update"])
        shown = self.show(item)
        self.assertNotIn("_conflicts", shown)
        self.assertEqual(len(shown["resume_here_notes"]), 1)
        self.assertEqual(shown["checkpoint_history"][-1]["next"]["text"],
                         "hold until Rick decides")
        self.assertEqual(self._choice(item)["by"], HOLDER)
        nxt = self.sync("--push-only")
        self.assertIn(REASON, nxt)
        self.assertNotIn("conflict: Resume here", nxt)
        return item, key

    def test_failure_on_the_checkpoint_write(self):
        self._fail_then_retry("checkpoint")

    def test_failure_on_the_sync_state_write(self):
        self._fail_then_retry("state")

    def test_failure_on_the_update_write(self):
        self._fail_then_retry("update")

    def test_resolve_without_failure_writes_each_event_once(self):
        item, _key, _remote = self._both_sides()
        before = self._ops(item)
        self._resolve(item, "remote")
        self.assertEqual(sorted(self._ops(item)[len(before):]),
                         ["checkpoint", "update"])


if __name__ == "__main__":
    unittest.main()
