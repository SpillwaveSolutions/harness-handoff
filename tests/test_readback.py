#!/usr/bin/env python3
"""Resume here read-back is gated by an adapter capability (#177) and costs
a fixed number of adapter calls per sync, not one per item (#179).

A wrapper adapter logs every call, then runs the fake adapter. It can also
drop the capability, or rename the system, in the capabilities output.
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_dispatch as _td  # noqa: E402
from test_dispatch import SHA, URL, Sandbox  # noqa: E402

WRAPPER = r'''#!/usr/bin/env python3
import json, os, subprocess, sys
fake = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fake", "adapter")
with open(os.environ["CALL_LOG"], "a", encoding="utf-8") as fh:
    fh.write(json.dumps(sys.argv[1:]) + "\n")
p = subprocess.run([sys.executable, fake, *sys.argv[1:]], stdin=sys.stdin,
                   capture_output=True, text=True)
out = p.stdout
if sys.argv[1:2] == ["capabilities"] and p.returncode == 0:
    caps = json.loads(out)
    mode = os.environ.get("CAPS_MODE", "")
    if mode == "no-readback":
        caps.pop("resume_here_readback", None)
    elif mode == "renamed":
        caps["system"] = "another-tracker"
    out = json.dumps(caps) + "\n"
sys.stdout.write(out)
sys.stderr.write(p.stderr)
sys.exit(p.returncode)
'''


class ReadbackSandbox(Sandbox):
    def setUp(self):
        super().setUp()
        wrapper = os.path.join(self.dir, "adapters", "logging-adapter")
        with open(wrapper, "w", encoding="utf-8") as fh:
            fh.write(WRAPPER)
        os.chmod(wrapper, 0o755)
        self.calls = os.path.join(self.dir, ".adapter-calls")
        self.env = dict(self.env, WORKLOG_TICKET_ADAPTER=wrapper,
                        CALL_LOG=self.calls)

    def mode(self, value):
        self.env = dict(self.env, CAPS_MODE=value)

    def logged(self):
        if not os.path.exists(self.calls):
            return []
        with open(self.calls, encoding="utf-8") as fh:
            return [json.loads(l) for l in fh if l.strip()]

    def reset_calls(self):
        if os.path.exists(self.calls):
            os.remove(self.calls)

    def checkpointed_items(self, n):
        items = []
        for i in range(n):
            item = self.wl("add", "Resume ticket %d" % i, "--priority", "P1",
                           "--body", "The description.").strip()
            self.wl("checkpoint", item, "--url", URL, "--sha", SHA,
                    "--baseline-revision", SHA,
                    "--baseline-command", "pytest -q",
                    "--baseline-result", "green",
                    "--next-action", "write the fold %d" % i)
            items.append(item)
        return items

    def edit_next(self, old, new):
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        for ticket in state["tickets"].values():
            body = ticket["item"]["body"]
            if old in body:
                ticket["item"]["body"] = body.replace(old, new, 1)
        with open(self.fake_state, "w", encoding="utf-8") as fh:
            json.dump(state, fh)

    @staticmethod
    def keys_pulls(calls):
        return [c for c in calls if c[:1] == ["pull"] and "--keys" in c]


class TestReadbackCapability(ReadbackSandbox):
    """#177. Read-back follows resume_here_readback, never the system name."""

    def test_adapters_declare_the_capability(self):
        caps = json.loads(self.fake("capabilities"))
        self.assertIs(caps["resume_here_readback"], True)
        github = os.path.join(_td.ROOT, "adapters", "github", "adapter")
        with open(github, encoding="utf-8") as fh:
            self.assertIn('"resume_here_readback": True', fh.read())

    def test_the_dispatcher_names_no_tracker_for_read_back(self):
        path = os.path.join(_td.ROOT, "bin", "wiki-ticket", "sync_dispatch.py")
        with open(path, encoding="utf-8") as fh:
            src = fh.read()
        self.assertNotIn('("github", "fake")', src)
        self.assertIn("resume_here_readback(caps)", src)

    def _tracker_edit(self):
        item, = self.checkpointed_items(1)
        self.sync("--push-only")
        self.edit_next("Next: write the fold 0", "Next: hold until Rick decides")
        self.reset_calls()
        return item, self.sync("--push-only")

    def test_without_the_capability_read_back_is_skipped(self):
        self.mode("no-readback")
        item, out = self._tracker_edit()
        self.assertNotIn("read the tracker's next action", out)
        self.assertEqual(self.keys_pulls(self.logged()), [])
        rec = self.show(item)["checkpoint_history"][-1]
        self.assertEqual(rec["next"]["text"], "write the fold 0")

    def test_the_capability_works_under_any_system_name(self):
        self.mode("renamed")
        item, out = self._tracker_edit()
        self.assertIn("read the tracker's next action", out)
        self.assertEqual(len(self.keys_pulls(self.logged())), 1)
        rec = self.show(item)["checkpoint_history"][-1]
        self.assertEqual(rec["next"]["text"], "hold until Rick decides")


class TestReadbackCallCount(ReadbackSandbox):
    """#179. Clean items with a stored hash are read back in one batched
    `pull --keys` per sync. The total adapter calls do not grow with N."""

    def _clean_sync_calls(self, n):
        self.checkpointed_items(n)
        self.sync("--push-only")
        self.reset_calls()
        out = self.sync("--push-only")
        self.assertIn("updated=0", out)
        return self.logged()

    def test_one_bulk_read_for_n_items(self):
        n = 6
        calls = self._clean_sync_calls(n)
        pulls = self.keys_pulls(calls)
        self.assertEqual(len(pulls), 1, calls)
        keys = pulls[0][pulls[0].index("--keys") + 1].split(",")
        self.assertEqual(len(keys), n)
        self.assertFalse([c for c in calls if c[:1] in (["get"], ["push"])],
                         calls)

    def test_call_count_is_constant_in_n(self):
        small = self._clean_sync_calls(2)
        large = self._clean_sync_calls(5)  # 7 items in all
        self.assertEqual(len(small), len(large), (small, large))
        self.assertEqual(len(self.keys_pulls(large)), 1)
        # capabilities, the remote observe pull, and the read-back pull
        self.assertLessEqual(len(large), 3, large)


if __name__ == "__main__":
    unittest.main()
