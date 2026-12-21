#!/usr/bin/env python3
"""plugin_sync writes the plugin's mirrored files and reports drift (#184)."""
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
import plugin_sync  # noqa: E402

SCRIPT = os.path.join(ROOT, "bin", "wiki-ticket", "plugin_sync.py")


class TestPluginSync(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        for src, _dst in plugin_sync.pairs(ROOT):
            os.makedirs(os.path.join(self.root, os.path.dirname(src)), exist_ok=True)
            shutil.copy2(os.path.join(ROOT, src), os.path.join(self.root, src))

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = plugin_sync.main(list(argv), root=self.root)
        return rc, out.getvalue() + err.getvalue()

    def test_pairs_cover_scripts_hooks_and_skills(self):
        dsts = [d for _s, d in plugin_sync.pairs(ROOT)]
        self.assertIn("plugin/scripts/checkpoint.py", dsts)
        self.assertIn("plugin/scripts/pre-commit", dsts)
        self.assertIn("plugin/hooks/scripts/session-end.sh", dsts)
        self.assertTrue(any(d.startswith(".claude/skills/") for d in dsts))

    def test_fresh_tree_has_every_copy_missing_and_check_fails(self):
        rc, out = self.run_main("--check")
        self.assertEqual(rc, 1)
        self.assertIn("copy missing", out)
        self.assertIn("run: python3 bin/wiki-ticket/plugin_sync.py", out)

    def test_write_then_check_is_clean(self):
        rc, out = self.run_main()
        self.assertEqual(rc, 0)
        self.assertIn("plugin_sync: wrote plugin/scripts/worklog", out)
        rc, out = self.run_main("--check")
        self.assertEqual(rc, 0, out)
        self.assertIn("copies match their sources", out)
        rc, out = self.run_main()
        self.assertIn("0 written", out)

    def test_edited_copy_is_reported_and_overwritten(self):
        self.run_main()
        copy = os.path.join(self.root, "plugin", "scripts", "smoke.py")
        with open(copy, "a") as fh:
            fh.write("# hand edit\n")
        rc, out = self.run_main("--check")
        self.assertEqual(rc, 1)
        self.assertIn("plugin/scripts/smoke.py: copy differs from bin/wiki-ticket/smoke.py", out)
        self.run_main()
        with open(copy) as fh:
            self.assertNotIn("# hand edit", fh.read())

    def test_missing_source_is_refused(self):
        os.remove(os.path.join(self.root, "bin", "wiki-ticket", "ulid.py"))
        rc, out = self.run_main("--check")
        self.assertEqual(rc, 1)
        self.assertIn("source missing", out)
        rc, out = self.run_main()
        self.assertEqual(rc, 2)
        self.assertIn("ulid.py is listed in plugin_sync but does not exist", out)

    def test_repo_is_in_sync_from_the_command_line(self):
        p = subprocess.run([sys.executable, SCRIPT, "--check"],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)


if __name__ == "__main__":
    unittest.main()
