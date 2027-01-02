#!/usr/bin/env python3
"""worklog checkpoint -- validate, refuse, and append. HH-T-001-1."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHA = "a" * 40
URL = "https://github.com/SpillwaveSolutions/wiki_ticket_sdd/commit/" + SHA


def write_log(lines):
    fd, path = tempfile.mkstemp(suffix=".jsonl")
    with os.fdopen(fd, "w") as fh:
        for line in lines:
            fh.write(json.dumps(line) + "\n")
    return path


class TestFoldAppends(unittest.TestCase):
    def test_two_checkpoints_stay_in_order(self):
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        from fold import fold
        path = write_log([
            {"ev": "01J8X2K4A0", "ts": "t", "actor": "ada", "item": "A",
             "op": "create", "set": {"title": "Resume", "status": "todo",
                                     "level": "task", "kind": "feature"}},
            {"ev": "01J8X2M900", "ts": "t1", "actor": "ada", "item": "A",
             "op": "checkpoint", "set": {"recorded_by": "ada", "next": {"text": "first"}}},
            {"ev": "01J8X4RR10", "ts": "t2", "actor": "bea", "item": "A",
             "op": "checkpoint", "set": {"recorded_by": "bea", "next": {"text": "second"}}},
        ])
        item = fold([path]).items["A"]
        self.assertEqual(
            [c["recorded_by"] for c in item["checkpoint_history"]],
            ["ada", "bea"])
        self.assertNotIn("transcript", json.dumps(item["checkpoint_history"]))
        self.assertNotEqual(item.get("status"), "blocked")

    def test_a_blocker_sets_status_blocked(self):
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        from fold import fold
        path = write_log([
            {"ev": "01J8X2K4A0", "ts": "t", "actor": "ada", "item": "A",
             "op": "create", "set": {"title": "Resume", "status": "todo",
                                     "level": "task", "kind": "feature",
                                     "owner": "bea"}},
            {"ev": "01J8X2M900", "ts": "t1", "actor": "ada", "item": "A",
             "op": "checkpoint", "set": {
                 "recorded_by": "ada",
                 "next": {"type": "blocker", "text": "claim mismatch",
                          "link": "https://example.test/claim",
                          "cleared_by": "bea"}}},
        ])
        item = fold([path]).items["A"]
        self.assertEqual(item["status"], "blocked")
        self.assertEqual(item["owner"], "bea")


class Sandbox(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="worklog-checkpoint-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        shutil.copytree(os.path.join(ROOT, "bin"), os.path.join(self.dir, "bin"))
        os.makedirs(os.path.join(self.dir, ".work"))

    def run_wl(self, *args):
        return subprocess.run(
            [sys.executable, os.path.join(self.dir, "bin", "wiki-ticket", "worklog"),
             "--actor", "ada", *args],
            cwd=self.dir, capture_output=True, text=True)

    def wl(self, *args):
        p = self.run_wl(*args)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return p.stdout.strip()

    def log(self):
        path = os.path.join(self.dir, ".work", "todo.jsonl")
        if not os.path.exists(path):
            return ""
        with open(path, encoding="utf-8") as fh:
            return fh.read()


class TestCheckpointCommand(Sandbox):
    def setUp(self):
        super().setUp()
        self.item = self.wl("add", "Resume the ticket")

    def ok(self, *extra):
        return self.wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green", *extra)

    def test_stores_time_and_worker(self):
        self.ok("--next-action", "write the fold")
        shown = json.loads(self.wl("show", self.item))
        history = shown["checkpoint_history"]
        self.assertEqual(len(history), 1)
        rec = history[0]
        self.assertEqual(rec["recorded_by"], "ada")
        self.assertTrue(rec["recorded_at"])
        self.assertEqual(rec["next"], {"type": "action", "text": "write the fold",
                                        "link": "", "cleared_by": ""})
        self.assertNotIn("transcript", rec)
        self.assertEqual(rec["revision"]["url"], URL)
        self.assertEqual(rec["baseline"]["result"], "green")
        words = shown["checkpoint_words"]
        self.assertIn(rec["recorded_at"], words)
        self.assertIn("ada", words)
        self.assertIn("Next action: write the fold.", words)
        self.assertIn(URL, words)
        self.assertIn(SHA, words)
        self.assertIn("Baseline: green.", words)
        self.assertNotIn("no checkpoint", words)

    def test_empty_ticket_asks_the_coordinator(self):
        shown = json.loads(self.wl("show", self.item))
        self.assertEqual(
            shown["checkpoint_words"], "no checkpoint: ask the coordinator")
        self.assertNotIn("checkpoint_history", shown)
        self.assertNotIn("Next action", shown["checkpoint_words"])
        self.assertNotIn("Blocker", shown["checkpoint_words"])

    def test_refused_write_leaves_the_previous_words(self):
        self.ok("--next-action", "write the fold")
        before = json.loads(self.wl("show", self.item))["checkpoint_words"]
        p = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "one", "--next-action", "two")
        self.assertNotEqual(p.returncode, 0)
        after = json.loads(self.wl("show", self.item))["checkpoint_words"]
        self.assertEqual(after, before)

    def test_blocker_is_named_in_words(self):
        link = "https://github.com/SpillwaveSolutions/planning-board/issues/430"
        self.ok("--blocker", "waiting on the board",
                "--blocker-link", link, "--cleared-by", "bea")
        words = json.loads(self.wl("show", self.item))["checkpoint_words"]
        self.assertIn("Blocker: waiting on the board (%s)." % link, words)
        self.assertIn("Baseline: green.", words)
        self.assertNotIn("Next action", words)

    def test_two_next_actions_store_nothing(self):
        before = self.log()
        p = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "one", "--next-action", "two")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("name one next action or one blocker", p.stderr)
        self.assertEqual(self.log(), before)
        shown = json.loads(self.wl("show", self.item))
        self.assertNotIn("checkpoint_history", shown)

    def test_bare_number_stores_nothing(self):
        before = self.log()
        p = self.run_wl(
            "checkpoint", self.item,
            "--url", "PR #5", "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "write the fold")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("give the full link", p.stderr)
        self.assertEqual(self.log(), before)

    def test_secret_stores_nothing(self):
        before = self.log()
        p = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "token=ghp_abcdefghijklmnopqrstuvwxyz")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("remove the secret", p.stderr)
        self.assertEqual(self.log(), before)

    def test_blocker_without_a_link_stores_nothing(self):
        before = self.log()
        p = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--blocker", "waiting on the board")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("link the authoritative record", p.stderr)
        self.assertEqual(self.log(), before)
        shown = json.loads(self.wl("show", self.item))
        self.assertEqual(shown["status"], "todo")
        self.assertNotIn("checkpoint_history", shown)

    def test_an_http_blocker_link_stores_nothing(self):
        # #174: blocker links must be https.
        before = self.log()
        p = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--blocker", "waiting on the board",
            "--blocker-link", "http://example.com/board/430",
            "--cleared-by", "bea")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("link the authoritative record", p.stderr)
        self.assertIn("https://", p.stderr)
        self.assertEqual(self.log(), before)

    def test_prose_that_looks_like_a_secret_names_the_keyword(self):
        # #175: the refusal names the matched keyword and how to reword.
        before = self.log()
        p = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "token: rotate-after-merge")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("remove the secret", p.stderr)
        self.assertIn("'token'", p.stderr)
        self.assertIn("reword", p.stderr)
        self.assertNotIn("rotate-after-merge", p.stderr)
        self.assertEqual(self.log(), before)
        self.ok("--next-action", "rotate the token after merge")

    def test_secret_refusal_names_the_kind_not_the_value(self):
        # #175: token-shaped matches name their kind and never echo the value.
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        import checkpoint
        import checkpoint_model
        cases = {
            "ghp_abcdefghijk": "GitHub token",
            "-----BEGIN RSA PRIVATE KEY-----": "private key",
            "sk-abcdefghijkl": "'sk-' API key",
            "xoxb-12345678": "Slack token",
            "AKIAABCDEFGHIJKLMNOP": "AWS access key",
            "PASSWORD = hunter22": "'password'",
        }
        for text, kind in cases.items():
            with self.assertRaises(checkpoint.Refused) as refused:
                checkpoint.build(
                    [text], [], URL, SHA, SHA, "pytest -q", "green", "",
                    None, "", "", "ada", "t", None)
            words = refused.exception.args[0]
            self.assertTrue(words.startswith("remove the secret"), words)
            self.assertIn(kind, words)
            self.assertNotIn(text, words)
        self.assertEqual(checkpoint_model._secret_words("other"), "remove the secret")

    def test_claim_mismatch_records_the_blocker(self):
        """HH-S-012. A resuming worker who does not hold the claim records
        the stop. The ticket shows status blocked, the text, the link, and
        who can clear it. The claim is not reconciled."""
        self.wl("update", self.item, "--owner", "bea")
        link = "https://github.com/SpillwaveSolutions/planning-board/issues/430"
        p = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--blocker", "claim mismatch",
            "--blocker-link", link,
            "--cleared-by", "bea")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("Status: blocked.", p.stdout)
        self.assertIn("Blocker: claim mismatch (%s)." % link, p.stdout)
        self.assertIn("Who can clear it: bea.", p.stdout)
        shown = json.loads(self.wl("show", self.item))
        self.assertEqual(shown["status"], "blocked")
        self.assertEqual(shown["owner"], "bea")
        nxt = shown["checkpoint_history"][-1]["next"]
        self.assertEqual(nxt["type"], "blocker")
        self.assertEqual(nxt["text"], "claim mismatch")
        self.assertEqual(nxt["link"], link)
        self.assertEqual(nxt["cleared_by"], "bea")
        words = shown["checkpoint_words"]
        self.assertIn("Status: blocked.", words)
        self.assertIn("Blocker: claim mismatch (%s)." % link, words)
        self.assertIn("Who can clear it: bea.", words)
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        import checkpoint
        section = checkpoint.resume_here(shown)
        self.assertIn("Next: BLOCKED claim mismatch (%s)" % link, section)
        self.assertIn("Status: blocked", section)
        self.assertIn("Who can clear it: bea", section)

    def test_blocker_is_stored_without_the_claim(self):
        self.wl("update", self.item, "--owner", "bea")
        self.ok("--blocker", "waiting on the board",
                "--blocker-link", "https://github.com/SpillwaveSolutions/planning-board/issues/430",
                "--cleared-by", "bea")
        shown = json.loads(self.wl("show", self.item))
        self.assertEqual(shown["checkpoint_history"][0]["next"]["type"], "blocker")

    def test_action_by_someone_else_is_refused(self):
        """HH-T-011-2 / #60. HH-S-011 / #14: a next-action write without the
        claim is refused with 'claim held by' and the holder, and the worker
        may record a blocker instead.
        Design: docs/harness-handoff/design/checkpoint.md."""
        self.wl("update", self.item, "--owner", "bea")
        before = self.log()
        p = self.run_wl(
            "checkpoint", self.item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "write the fold")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("claim held by bea", p.stderr)
        self.assertIn("you may record a blocker instead", p.stderr)
        self.assertEqual(self.log(), before)

    def test_a_new_checkpoint_keeps_the_earlier_one(self):
        """HH-T-011-1 / #59. HH-S-011 / #14: a permitted next action appends
        a checkpoint, the ticket shows it, and the earlier checkpoint stays
        in history after compaction.
        Design: docs/harness-handoff/design/checkpoint.md."""
        self.ok("--next-action", "draft the reader")
        self.ok("--next-action", "write the fold")
        shown = json.loads(self.wl("show", self.item))
        history = shown["checkpoint_history"]
        self.assertEqual(
            [c["next"]["text"] for c in history],
            ["draft the reader", "write the fold"])
        self.assertIn("Next action: write the fold.", shown["checkpoint_words"])
        self.assertNotIn("draft the reader", shown["checkpoint_words"])
        self.wl("compact", "--yes")
        shown = json.loads(self.wl("show", self.item))
        self.assertEqual(
            [c["next"]["text"] for c in shown["checkpoint_history"]],
            ["draft the reader", "write the fold"])
        self.assertIn("Next action: write the fold.", shown["checkpoint_words"])
        self.assertEqual(shown["checkpoint_history"][0]["recorded_by"], "ada")
        self.assertEqual(shown["checkpoint_history"][1]["recorded_by"], "ada")


class TestResumeHere(unittest.TestCase):
    """HH-T-003-1 / #43. HH-S-003: given a checkpoint, when the holding
    worker syncs, the tracker ticket shows the same Resume here section.
    Design: docs/harness-handoff/design/resume-here-sync.md (WF-001)."""

    def setUp(self):
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        self.dir = tempfile.mkdtemp(prefix="worklog-resume-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        self.here = os.getcwd()
        os.chdir(self.dir)
        self.addCleanup(os.chdir, self.here)

    def record(self, **extra):
        rec = {
            "recorded_at": "2026-12-13T02:17:00Z",
            "recorded_by": "ada",
            "baseline": {"revision": SHA, "command": "pytest -q",
                         "result": "green", "detail": "", "ran_at": "t"},
            "revision": {"url": URL, "sha": SHA},
            "next": {"type": "action", "text": "write the fold",
                     "link": "", "cleared_by": ""},
        }
        rec.update(extra)
        return rec

    def test_section_names_the_checkpoint(self):
        import checkpoint
        link = "https://github.com/SpillwaveSolutions/planning-board/issues/430"
        item = {"checkpoint_history": [self.record(
            next={"type": "blocker", "text": "claim mismatch",
                  "link": link, "cleared_by": "bea"},
            evidence=[{"check": "PR checks", "result": "green",
                       "revision": SHA, "link": URL},
                      {"check": "old run", "result": "green",
                       "revision": "b" * 40, "link": URL}])]}
        text = checkpoint.resume_here(item)
        self.assertTrue(text.startswith("<!-- resume-here -->"))
        self.assertTrue(text.endswith("<!-- /resume-here -->"))
        self.assertIn("Resume here (ada, 2026-12-13T02:17:00Z)", text)
        self.assertIn("Baseline: %s smoke check: green" % SHA, text)
        self.assertIn("Artifact: %s" % URL, text)
        self.assertIn("revision %s" % SHA, text)
        self.assertIn("Next: BLOCKED claim mismatch (%s)" % link, text)
        self.assertIn("PR checks green @ %s current" % SHA, text)
        self.assertIn("old run green @ %s stale" % ("b" * 40), text)
        self.assertIsNone(checkpoint.resume_here({"title": "empty"}))

    def test_sync_body_carries_the_section_and_leaves_the_item(self):
        import canonical
        import sync_dispatch
        item = {"id": "01AAAAAAAAAAAAAAAAAAAAAAAA", "title": "Resume",
                "body": "The description.", "level": "task",
                "checkpoint_history": [self.record()]}
        caps = {"types": {"task": "Issue", "story": "Issue", "epic": None}}
        disp = sync_dispatch.Dispatcher(adapter="/bin/true")
        plain = {"id": item["id"], "title": item["title"],
                 "body": item["body"], "level": "task"}
        before = canonical.canonical_hash(
            disp.outbound(plain, caps))
        pushed = disp.outbound(item, caps)
        self.assertEqual(item["body"], "The description.")
        self.assertIn("The description.", pushed["body"])
        self.assertIn("Next: write the fold", pushed["body"])
        self.assertIn("<!-- resume-here -->", pushed["body"])
        self.assertNotEqual(before, canonical.canonical_hash(pushed))
        again = disp.outbound(item, caps)
        self.assertEqual(canonical.canonical_hash(pushed),
                         canonical.canonical_hash(again))


class TestCitationRoots(unittest.TestCase):
    def test_src_is_cited_when_git_tracks_it(self):
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        import doc_verify
        d = tempfile.mkdtemp(prefix="doc-verify-roots-")
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        subprocess.check_call(["git", "init"], cwd=d,
                              stdout=subprocess.DEVNULL)
        os.makedirs(os.path.join(d, "src"))
        with open(os.path.join(d, "src", "main.py"), "w") as fh:
            fh.write("x = 1\n")
        subprocess.check_call(["git", "add", "src/main.py"], cwd=d)
        subprocess.check_call(
            ["git", "-c", "user.email=t@example.com", "-c", "user.name=T",
             "commit", "-m", "add src"], cwd=d, stdout=subprocess.DEVNULL)
        here = os.getcwd()
        os.chdir(d)
        try:
            got = doc_verify.citations("`src/main.py`, lines 1-1")
        finally:
            os.chdir(here)
        self.assertEqual(got[0]["path"], "src/main.py")

    def test_config_roots_replace_the_default(self):
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        import doc_verify
        d = tempfile.mkdtemp(prefix="doc-verify-cfg-")
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        os.makedirs(os.path.join(d, ".work"))
        with open(os.path.join(d, ".work", "config.yml"), "w") as fh:
            fh.write("doc_verify:\n  citation_roots: src,e2e\n")
        here = os.getcwd()
        os.chdir(d)
        try:
            self.assertEqual(doc_verify.citation_roots(), ("src", "e2e"))
            self.assertEqual(doc_verify.citations("`bin/fold.py:1`"), [])
            self.assertEqual(
                doc_verify.citations("`src/main.py:4`")[0]["path"], "src/main.py")
        finally:
            os.chdir(here)

    def test_zero_matches_warn_and_do_not_fail_strict(self):
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        import doc_verify
        d = tempfile.mkdtemp(prefix="doc-verify-empty-")
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        path = os.path.join(d, "notes.md")
        with open(path, "w") as fh:
            fh.write("See `src/main.py:4`.\n```\ncode\n```\n")
        here = os.getcwd()
        os.chdir(d)
        try:
            findings, summary = doc_verify.verify(records={
                "k": {"source": "notes.md", "doc_type": "guide"}})
        finally:
            os.chdir(here)
        self.assertEqual(summary["uncited"], 1)
        self.assertEqual(findings[0]["verdict"], "uncited")
        self.assertEqual(doc_verify.failing(findings), [])


class TestLiveBanner(unittest.TestCase):
    def test_live_banner_has_no_em_dash(self):
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        import ia_render
        rec = {"truth_state": "current", "doc_type": "guide",
               "source": "README.md"}
        text = ia_render.banner(rec, {})
        self.assertNotIn("\u2014", text)
        self.assertIn("living version", text)



class TestFacade(unittest.TestCase):
    """#183, council F2: checkpoint.py is a facade over three modules.
    Pin what it exports and that the model depends on neither sibling."""

    EXPORTS = ['EMPTY', 'GATE_REFUSAL', 'KEEP_THE_NOTE', 'MARKER', 'PASSING', 'RESUME_END', 'RESUME_START', 'Refused', 'SECRET', 'SHORT_REV', 'SPONSOR_STANDS', 'TRACKER_FALLBACK', 'UNVERIFIED', 'adopt_next_action', 'adopt_resume_choice', 'bare_name', 'baseline_source_words', 'block_hash', 'block_who_when', 'blocker_words', 'build', 'choice_report', 'deps_ready', 'evidence_words', 'factory_words', 'gate_permits_write', 'handoff_list', 'import_drift', 'is_full_revision', 'is_passing', 'is_sponsor', 'known_workers', 'latest', 'load_sponsors', 'load_workers', 'missing_words', 'names_sponsor', 'next_is_permitted', 'next_line', 'not_sponsor_words', 'only_next_action', 'override_words', 'parse_imports', 'preaction_words', 'prerequisite_words', 'resume_block', 'resume_here', 'secret_refusal', 'session_check', 'session_check_words', 'show_words', 'strip_resume', 'verdict_words', 'words']

    def setUp(self):
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))

    def test_the_facade_exports_exactly_the_public_names(self):
        import checkpoint
        self.assertEqual(set(checkpoint.__all__), set(self.EXPORTS))
        for name in self.EXPORTS:
            self.assertTrue(hasattr(checkpoint, name), name)

    def test_the_old_private_name_is_gone(self):
        import checkpoint
        import checkpoint_model
        for module in (checkpoint, checkpoint_model):
            self.assertFalse(hasattr(module, "_latest"), module.__name__)

    def test_the_model_imports_neither_sibling(self):
        import ast
        path = os.path.join(ROOT, "bin", "wiki-ticket", "checkpoint_model.py")
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module)
        self.assertFalse(imported & {"checkpoint", "checkpoint_words",
                                     "checkpoint_tracker"}, imported)


if __name__ == "__main__":
    unittest.main()
