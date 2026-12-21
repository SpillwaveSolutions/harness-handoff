#!/usr/bin/env python3
"""HH-S-013 / #16. Delegate subtasks under a parent, each with its own holder
and its own empty checkpoint. An unknown holder is refused, the name is shown,
and nothing is written (FR-013, TR-008)."""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_preaction  # noqa: E402

BIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "bin", "wiki-ticket")
sys.path.insert(0, BIN)
import checkpoint  # noqa: E402

WORKERS = "handoff:\n  workers:\n    - ada\n    - bea\n    - cy\n    - dee\n"


class Delegate(unittest.TestCase):
    setUp = test_preaction.PreactionRead.setUp
    run_wl = test_preaction.PreactionRead.run_wl
    wl = test_preaction.PreactionRead.wl
    log_text = test_preaction.PreactionRead.log_text

    def config(self, text):
        with open(os.path.join(self.dir, ".work", "config.yml"), "w") as fh:
            fh.write(text)

    def show(self, item):
        return json.loads(self.wl("show", item))

    def delegate(self, *pairs):
        args = ["delegate", self.item]
        for title, holder in pairs:
            args += ["--title", title, "--holder", holder]
        return self.run_wl(*args)

    def test_four_subtasks_name_the_parent_a_holder_and_no_checkpoint(self):
        self.config(WORKERS)
        self.wl("update", self.item, "--kind", "feature", "--milestone", "REL-002")
        p = self.delegate(("Fold", "ada"), ("Render", "bea"),
                          ("Sync", "cy"), ("Docs", "dee"))
        self.assertEqual(p.returncode, 0, p.stderr)
        lines = p.stdout.strip().splitlines()
        self.assertEqual(len(lines), 4)
        for line, holder in zip(lines, ("ada", "bea", "cy", "dee")):
            child = self.show(line.split()[0])
            self.assertEqual(child["parent"], self.item)
            self.assertEqual(child["owner"], holder)
            self.assertEqual(child["checkpoint_history"], [])
            self.assertEqual(child["checkpoint_words"],
                             "no checkpoint: ask the coordinator")
            self.assertEqual(child["level"], "subtask")
            self.assertEqual(child["kind"], "feature")
            self.assertEqual(child["milestone"], "REL-002")
            self.assertIn("holder %s" % holder, line)

    def test_an_unknown_holder_writes_nothing_and_is_named(self):
        self.config(WORKERS)
        before = self.log_text()
        p = self.delegate(("Fold", "ada"), ("Render", "zed"))
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("unknown holder: zed", p.stderr)
        self.assertEqual(self.log_text(), before)

    def test_only_the_holder_may_record_the_next_action(self):
        self.config(WORKERS)
        child = self.delegate(("Fold", "bea")).stdout.split()[0]
        p = self.run_wl("checkpoint", child, "--url", test_preaction.URL,
                        "--sha", test_preaction.CURRENT,
                        "--baseline-revision", test_preaction.CURRENT,
                        "--baseline-command", "pytest -q",
                        "--baseline-result", "green", "--next-action", "go")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("claim held by bea", p.stderr)
        self.assertEqual(self.show(child)["checkpoint_history"], [])

    def test_a_configured_roster_refuses_an_unlisted_caller(self):
        self.config("handoff:\n  workers:\n    - bea\n")
        before = self.log_text()
        p = self.delegate(("Fold", "ada"))
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("unknown holder: ada", p.stderr)
        self.assertEqual(self.log_text(), before)

    def test_without_a_roster_the_log_names_the_known_workers(self):
        self.config(WORKERS)
        self.assertEqual(self.delegate(("Fold", "bea")).returncode, 0)
        self.config("other: {}\n")
        p = self.delegate(("Render", "bea"))
        self.assertEqual(p.returncode, 0, p.stderr)
        p = self.delegate(("Sync", "ada"))
        self.assertEqual(p.returncode, 0, p.stderr)
        p = self.delegate(("Docs", "nobody"))
        self.assertIn("unknown holder: nobody", p.stderr)

    def test_a_blank_title_writes_nothing(self):
        self.config(WORKERS)
        before = self.log_text()
        p = self.delegate(("  ", "ada"))
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("cannot be blank", p.stderr)
        self.assertEqual(self.log_text(), before)

    def test_pairs_and_closed_parents_are_refused(self):
        self.config(WORKERS)
        p = self.run_wl("delegate", self.item, "--title", "Fold")
        self.assertIn("in pairs", p.stderr)
        self.wl("close", self.item)
        p = self.delegate(("Fold", "ada"))
        self.assertIn("is closed", p.stderr)

    def test_an_inline_roster_and_a_story_parent(self):
        self.config("handoff:\n  workers: [ada, 'bea']  # team\n")
        story = self.wl("add", "Story", "--level", "story", "--kind", "bug")
        p = self.run_wl("delegate", story, "--title", "T", "--holder", "bea")
        self.assertEqual(p.returncode, 0, p.stderr)
        child = self.show(p.stdout.split()[0])
        self.assertEqual(child["level"], "task")
        self.assertEqual(child["kind"], "bug")


class TestRoster(unittest.TestCase):
    def test_missing_file_and_key(self):
        self.assertIsNone(checkpoint.load_workers("/nonexistent/config.yml"))

    def test_block_list_ends_at_the_next_key(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".yml", delete=False) as fh:
            fh.write("handoff:\n  workers:\n    - ada\n  checks:\n    smoke: x\n"
                     "other:\n  workers: [no]\n")
        self.addCleanup(os.remove, fh.name)
        self.assertEqual(checkpoint.load_workers(fh.name), ["ada"])

    def parse(self, text):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".yml", delete=False) as fh:
            fh.write(text)
        self.addCleanup(os.remove, fh.name)
        return checkpoint.load_workers(fh.name)

    def test_an_indentless_block_list(self):
        self.assertEqual(self.parse("handoff:\n  workers:\n  - ada\n  - bea\n"
                                    "  checks: x\n"), ["ada", "bea"])

    def test_a_nested_workers_key_is_not_the_roster(self):
        self.assertEqual(self.parse("handoff:\n  workers: [ada]\n  team:\n"
                                    "    workers: [zed]\n"), ["ada"])

    def test_an_unreadable_config_stops(self):
        import tempfile
        d = tempfile.mkdtemp()
        self.addCleanup(os.rmdir, d)
        with self.assertRaises(SystemExit):
            checkpoint.load_workers(d)

    def test_the_log_roster_reads_owners_and_checkpoint_authors(self):
        items = {"a": {"owner": "bea"},
                 "b": {"checkpoint_history": [{"recorded_by": "cy"}]}}
        self.assertEqual(checkpoint.known_workers(items, "/nonexistent", "ada"),
                         {"ada", "bea", "cy"})
        self.assertEqual(checkpoint.known_workers(items, "/nonexistent"),
                         {"bea", "cy"})


if __name__ == "__main__":
    unittest.main()
