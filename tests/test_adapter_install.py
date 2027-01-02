#!/usr/bin/env python3
"""The written steps to get a ticket adapter work in an empty repository, and
every page gives the same ones. No install command names the old repository
(worklog 01MB9E80ZV, #284)."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = "https://github.com/SpillwaveSolutions/harness-handoff"
INSTALLS = re.compile(r"(marketplace add|npx skills add|git clone)\b.*wiki_ticket_sdd")


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def copy_steps(text):
    """The shell lines that copy the adapters, without their indentation."""
    lines = [line.strip() for line in text.splitlines()]
    start = lines.index("src=$(mktemp -d)")
    return lines[start:start + 4]


def guidance():
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "bin", "wiki-ticket", "worklog"),
         "adapter", "init"], capture_output=True, text=True, check=True).stdout


class TestAdapterInstall(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="worklog-adapter-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo = os.path.join(self.tmp, "repo")
        self.source = os.path.join(self.tmp, "source")
        # The steps clone a tag from GitHub. Git reads this copy instead.
        self.env = dict(os.environ, GIT_CONFIG_COUNT="3",
                        GIT_CONFIG_KEY_0="url.file://%s.insteadOf" % self.source,
                        GIT_CONFIG_VALUE_0=SOURCE,
                        GIT_CONFIG_KEY_1="user.name", GIT_CONFIG_VALUE_1="t",
                        GIT_CONFIG_KEY_2="user.email",
                        GIT_CONFIG_VALUE_2="t@test.invalid")
        self.env.pop("WORKLOG_TICKET_ADAPTER", None)
        shutil.copytree(os.path.join(ROOT, "adapters"),
                        os.path.join(self.source, "adapters"))
        version = self.sh(ROOT, sys.executable, "bin/wiki-ticket/worklog",
                          "--version").stdout.split()[1]
        for args in (("init", "-q", "-b", "main"), ("add", "-A"),
                     ("commit", "-qm", "adapters"), ("tag", "v" + version)):
            self.sh(self.source, "git", *args)
        os.mkdir(self.repo)
        self.sh(self.repo, "git", "init", "-q", "-b", "main")
        self.sh(self.repo, "bash",
                os.path.join(ROOT, "plugin", "scripts", "init.sh"))

    def sh(self, cwd, *args, check=True):
        p = subprocess.run(args, cwd=cwd, env=self.env, capture_output=True,
                           text=True)
        if check:
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return p

    def check_adapter(self, **kwargs):
        return self.sh(self.repo, "bin/wiki-ticket/worklog", "adapter",
                       "check", **kwargs)

    def test_the_steps_end_with_a_valid_github_adapter(self):
        config = os.path.join(self.repo, ".work", "config.yml")
        with open(config, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("ticketing:\n  system: none", text)
        with open(config, "w", encoding="utf-8") as fh:
            fh.write(text.replace("ticketing:\n  system: none",
                                  "ticketing:\n  system: github\n"
                                  "  project: owner/repo"))
        missing = self.check_adapter(check=False)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("worklog adapter init", missing.stderr)
        self.sh(self.repo, "bash", "-ec", "\n".join(copy_steps(guidance())))
        self.assertIn("adapter ok: github", self.check_adapter().stdout)


class TestInstallText(unittest.TestCase):
    def test_every_page_gives_the_same_steps(self):
        steps = copy_steps(guidance())
        self.assertIn(SOURCE, steps[2])
        for rel in ("plugin/skills/ticket-sync/SKILL.md",
                    ".claude/skills/ticket-sync/SKILL.md",
                    "docs/user_guide/cli-reference.md"):
            self.assertEqual(copy_steps(read(rel)), steps, rel)

    def test_no_install_command_names_the_old_repository(self):
        files = subprocess.run(
            ["git", "ls-files", "README.md", "docs", "plugin"], cwd=ROOT,
            capture_output=True, text=True, check=True).stdout.split("\n")
        # Plans, reports, and generated pages are a record of their day.
        past = ("docs/plans/", "docs/status/", "docs/designs/", "docs/.index/",
                "docs/roadmap", "plugin/CHANGELOG.md")
        found = [rel for rel in files
                 if rel.endswith(".md") and not rel.startswith(past)
                 and INSTALLS.search(read(rel))]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
