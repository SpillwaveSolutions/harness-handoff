#!/usr/bin/env python3
"""Credential-shaped text never reaches the log through a tracker's Resume
here section: `conflict`, `keep-next` and `resolve` refuse it, and a sync
names the ticket and goes on (worklog 01MB9E80KT, #281)."""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_dispatch import HOLDER, ResumeConflictHelpers, Sandbox  # noqa: E402

VALUE = "abcd1234efgh5678"
SECRET = "use token=" + VALUE + " now"


class SecretSandbox(ResumeConflictHelpers, Sandbox):
    def state_file(self):
        with open(self.fake_state, encoding="utf-8") as fh:
            return json.load(fh)

    def edit_body(self, item, old, new):
        """Change one ticket's body in the tracker. Returns its key."""
        state = self.state_file()
        key = self.show(item)["external"]["key"]
        body = state["tickets"][key]["item"]["body"]
        self.assertIn(old, body)
        state["tickets"][key]["item"]["body"] = body.replace(old, new, 1)
        with open(self.fake_state, "w", encoding="utf-8") as fh:
            json.dump(state, fh)
        return key

    def pushed(self, title="Resume the ticket", action="write the fold"):
        item = self.wl("add", title, "--priority", "P1",
                       "--body", "The description.").strip()
        self._checkpoint(item, action)
        self.sync("--push-only")
        return item

    def refuse(self, *args):
        before = self._log_text()
        p = self.run_wl(*args)
        self.assertNotEqual(p.returncode, 0, p.stdout)
        self.assertIn("remove the secret", p.stderr)
        self.assertNotIn(VALUE, p.stdout + p.stderr)
        self.assertEqual(self._log_text(), before)
        return p.stderr


class TestCommandsRefuse(SecretSandbox):
    def test_keep_next(self):
        item = self.pushed()
        self.refuse("keep-next", item, "--text", SECRET, "--edited-by", "bea")
        self.refuse("keep-next", item, "--text", "hold", "--edited-by", SECRET)

    def test_conflict_checks_both_sides(self):
        item = self.pushed()
        for local, remote in ((SECRET, "plain"), ("plain", SECRET)):
            self.refuse("conflict", item, "--field", "resume_here",
                        "--local", local, "--remote", remote,
                        "--remote-rev", "r1")

    def test_resolve_of_a_conflict_an_older_version_recorded(self):
        # 0.25.4 recorded the text. Neither side may be written again, and
        # a clean conflict from the next sync can be settled.
        item, key, _remote = self._both_sides()
        path = os.path.join(self.dir, ".work", "todo.jsonl")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self._log_text_before.replace(
                "hold until Rick decides", SECRET))
        for take in ("local", "remote"):
            err = self.refuse("--actor", HOLDER, "resolve", item, "--field",
                              "resume_here", "--take", take, "--reason", "why")
            self.assertIn("run worklog sync and resolve again", err)
        self.sync("--push-only")  # the ticket holds the clean text
        self._resolve(item, "remote")
        self.assertEqual(
            self.show(item)["checkpoint_history"][-1]["next"]["text"],
            "hold until Rick decides")

    def _both_sides(self, *args, **kwargs):
        out = super()._both_sides(*args, **kwargs)
        self._log_text_before = self._log_text()
        return out

    def test_resolve_reason(self):
        item, _key, _remote = self._both_sides()
        self.refuse("--actor", HOLDER, "resolve", item, "--field",
                    "resume_here", "--take", "remote", "--reason", SECRET)


class TestSync(SecretSandbox):
    def check_named(self, item, key, other):
        """The sync names the ticket, keeps quiet about the text, writes
        neither side, and still pushes the other ticket."""
        self.wl("update", other, "--priority", "P0")
        before, body = self._log_text(), self._body(key)
        for args in (("--dry-run",), ()):
            out = self.sync("--push-only", *args)
            self.assertIn("Resume here section on %s" % key, out)
            self.assertNotIn(VALUE, out)
            self.assertEqual(self._log_text(), before)
            self.assertEqual(self._body(key), body)
        other_key = self.show(other)["external"]["key"]
        self.assertEqual(
            self.state_file()["tickets"][other_key]["item"]["priority"], "P0")

    def test_an_edited_next_action(self):
        item = self.pushed()
        other = self.pushed("Another ticket")
        key = self.edit_body(item, "write the fold", SECRET)
        self.check_named(item, key, other)
        self.edit_body(item, SECRET, "hold for Rick")
        self.sync("--push-only")
        self.assertEqual(
            self.show(item)["checkpoint_history"][-1]["next"]["text"],
            "hold for Rick")

    def test_both_sides_changed(self):
        item = self.pushed()
        other = self.pushed("Another ticket")
        key = self.edit_body(item, "write the fold", SECRET)
        self._checkpoint(item, "route review to the worker")
        self.check_named(item, key, other)
        self.edit_body(item, SECRET, "hold for Rick")
        self.assertIn("conflict: Resume here", self.sync("--push-only"))
        self._resolve(item, "remote")
        self.assertEqual(
            self.show(item)["checkpoint_history"][-1]["next"]["text"],
            "hold for Rick")

    def test_our_own_old_text_can_be_replaced(self):
        # An older version copied the text and pushed it back, so the section
        # matches the last push. A new checkpoint still replaces it, and the
        # report of what it replaced does not show it.
        item = self.pushed()
        key = self.edit_body(item, "write the fold", SECRET)
        path = os.path.join(self.dir, ".work", "sync-state.json")
        sys.path.insert(0, os.path.join(self.dir, "bin", "wiki-ticket"))
        self.addCleanup(sys.path.pop, 0)
        import checkpoint
        with open(path, encoding="utf-8") as fh:
            state = json.load(fh)
        state["items"][item]["resume_here_hash"] = checkpoint.block_hash(
            checkpoint.resume_block(self._body(key)))
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(state, fh)
        self._checkpoint(item, "start over")
        out = self.sync("--push-only")
        self.assertIn("start over", self._body(key))
        self.assertNotIn(VALUE, self._body(key) + out)
        self.assertIn("looks like it holds a credential", out)

    def test_a_pull_conflict_names_the_ticket_and_holds_the_cursor(self):
        item = self.wl("add", "Contested", "--priority", "P1").strip()
        self.sync()
        cursor = self.cursor()
        self.wl("update", item, "--title", "Local title")
        key = self.edit_remote(
            lambda t: t["item"].__setitem__("title", SECRET))
        before = self._log_text()
        out = self.sync("--pull-only")
        self.assertIn("title on %s looks like it holds a credential" % key, out)
        self.assertNotIn(VALUE, out)
        self.assertEqual(self._log_text(), before)
        self.assertEqual(self.cursor(), cursor)
        self.edit_remote(lambda t: t["item"].__setitem__("title", "Plain"))
        self.sync("--pull-only")
        self.assertEqual(self.show(item)["_conflicts"][-1]["remote"], "Plain")

    def test_a_refused_push_names_the_ticket(self):
        # The adapter refuses the push (exit 5), and the sync records what
        # differs, except for text that looks like a credential.
        item = self.wl("add", "Conflicted", "--priority", "P1").strip()
        self.sync("--push-only")
        self.wl("update", item, "--title", "Local title")
        key = self.edit_remote(
            lambda t: t["item"].__setitem__("title", SECRET))
        wrapper = os.path.join(self.dir, "adapters", "refusing-adapter")
        with open(wrapper, "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\n[ \"$1\" = push ] && exit 5\n"
                     "exec '%s' '%s' \"$@\"\n" % (sys.executable, self.adapter))
        os.chmod(wrapper, 0o755)
        self.env = dict(self.env, WORKLOG_TICKET_ADAPTER=wrapper)
        out = self.sync("--push-only")
        self.assertIn("title on %s looks like it holds a credential" % key, out)
        self.assertNotIn(VALUE, out)
        self.assertNotIn(VALUE, self._log_text())


if __name__ == "__main__":
    unittest.main()
