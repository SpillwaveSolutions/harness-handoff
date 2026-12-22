#!/usr/bin/env python3
"""#213. Release 1 exit fixtures.

The fixtures and their exit bars are in
docs/harness-handoff/tech-docs/acceptance-fixtures.md (Release 1) and
docs/harness-handoff/14-release-plan.md (REL-001):

- Cold start: four variants, 10 runs each. Every product read names the
  correct first action. No gate is recorded as passed. The read writes
  nothing, starts no adapter, and runs no smoke check.
- Round trip: 20 runs over five cases. Zero lost edits.
- Compaction: 30 consecutive compactions. Zero lost checkpoints, open
  conflicts, unresolved blockers, unsynced changes, or referenced
  prerequisites.
- Marking: the four cold-start variants, 10 runs each. Zero wrong current
  or stale marks.

These fixtures check what the product shows a resuming worker. Whether an
agent then takes that action (the O-001 measure, Q-008) needs runs by a
real agent and is not measured here.

Each run uses its own revisions and texts, so a run cannot pass by reading
another run's output.
"""
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_dispatch as _td  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = 10
CLAIM = "https://github.com/SpillwaveSolutions/planning-board/issues/430"
PREREQ = "https://github.com/SpillwaveSolutions/harness-handoff/issues/7"
BLOCKER = "https://github.com/SpillwaveSolutions/harness-handoff/issues/37"
REPO = "https://github.com/SpillwaveSolutions/harness-handoff/commit/"
# A dead proxy: any network call the read makes fails instead of leaving
# the machine (NFR-003).
NO_NET = {"HTTPS_PROXY": "http://127.0.0.1:9", "HTTP_PROXY": "http://127.0.0.1:9",
          "https_proxy": "http://127.0.0.1:9", "http_proxy": "http://127.0.0.1:9",
          "NO_PROXY": "", "no_proxy": ""}


def sha(*parts):
    return hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest()


class Run:
    """One fresh repository, one worker, one ticket."""

    def __init__(self, case):
        self.case = case
        self.dir = tempfile.mkdtemp(prefix="worklog-rel001-")
        case.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        shutil.copytree(os.path.join(ROOT, "bin"), os.path.join(self.dir, "bin"))
        os.makedirs(os.path.join(self.dir, ".work"))
        self.wl_path = os.path.join(self.dir, "bin", "wiki-ticket", "worklog")
        self.stamp = os.path.join(self.dir, "adapter-started")
        self.adapter = os.path.join(self.dir, "exit-on-call")
        with open(self.adapter, "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\nprintf 'called\\n' >> %s\nexit 1\n"
                     % shlex.quote(self.stamp))
        os.chmod(self.adapter, 0o755)
        self.smoke = os.path.join(self.dir, "smoke-ran")

    def run(self, *args, env=None):
        base = dict(os.environ)
        base["WORKLOG_NO_SESSION_WARN"] = "1"
        base.update(env or {})
        return subprocess.run(
            [sys.executable, self.wl_path, "--actor", "ada", *args],
            cwd=self.dir, capture_output=True, text=True, env=base)

    def wl(self, *args):
        p = self.run(*args)
        self.case.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return p.stdout.strip()

    def log_bytes(self):
        out = {}
        for name in sorted(os.listdir(os.path.join(self.dir, ".work"))):
            with open(os.path.join(self.dir, ".work", name), "rb") as fh:
                out[name] = fh.read()
        return out

    def events(self):
        path = os.path.join(self.dir, ".work", "todo.jsonl")
        with open(path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def cold_read(self, item):
        """A fresh process with no network and an adapter that fails if
        started. Returns the words and the history; checks the read wrote
        nothing and ran nothing."""
        before = self.log_bytes()
        env = dict(NO_NET, WORKLOG_TICKET_ADAPTER=self.adapter)
        p = self.run("show", item, env=env)
        self.case.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.case.assertFalse(os.path.exists(self.stamp), "the read started the adapter")
        self.case.assertFalse(os.path.exists(self.smoke), "the read ran the smoke check")
        self.case.assertEqual(self.log_bytes(), before, "the read wrote to the log")
        return json.loads(p.stdout)


class ColdStart(unittest.TestCase):
    """Four variants, 10 runs each. Each run also carries the marking check:
    every evidence row is marked current exactly when its revision is the
    checkpoint's revision."""

    def setUp(self):
        self.tally = {}

    def red_repo(self, run, n):
        """A repository whose recorded smoke check fails at its revision."""
        check = "open-the-book-%d" % n
        os.makedirs(os.path.join(run.dir, "checks"))
        with open(os.path.join(run.dir, "checks", "book.sh"), "w",
                  encoding="utf-8") as fh:
            fh.write("#!/bin/sh\necho 'the book did not open %d' >&2\nexit 3\n" % n)
        with open(os.path.join(run.dir, ".work", "config.yml"), "w",
                  encoding="utf-8") as fh:
            fh.write("handoff:\n  enabled: true\n  checks:\n"
                     "    %s: sh checks/book.sh\n" % check)
        git = ["git", "-c", "user.email=t@example.com", "-c", "user.name=t"]
        for args in (["init", "-q", "-b", "main"], ["add", "checks"],
                     ["commit", "-q", "-m", "checks"]):
            subprocess.run(git + args, cwd=run.dir, check=True,
                           capture_output=True)
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=run.dir,
                              check=True, capture_output=True, text=True)
        return check, head.stdout.strip()

    def seed(self, n, variant):
        run = Run(self)
        item = run.wl("add", "Resume ticket %d (%s)" % (n, variant))
        current = sha(variant, n, "current")
        check = None
        if variant == "red":
            check, current = self.red_repo(run, n)
        older = sha(variant, n, "older")
        url = REPO + current
        action = "write fold step %d for %s" % (n, variant)
        args = [
            "checkpoint", item, "--url", url, "--sha", current,
            "--baseline-revision", current,
            "--baseline-command", check or "touch %s" % run.smoke,
            "--baseline-result", "green",
            "--next-action", action,
            "--evidence-check", "PR checks", "--evidence-result", "green",
            "--evidence-revision", current,
            "--claim-holder", "ada", "--claim-reader", "ada",
            "--claim-match", "true", "--claim-link", CLAIM,
            "--claim-as-of", "09:%02d" % n,
            "--prereq-id", "HH-S-007", "--prereq-state", "done",
            "--prereq-link", PREREQ,
        ]
        expect_marks = ["current"]
        if variant == "claim":
            i = args.index("--claim-holder")
            args[i + 1] = "bea%d" % n
            i = args.index("--claim-match")
            args[i + 1] = "false"
        elif variant == "red":
            i = args.index("--baseline-result")
            args[i + 1] = "red"
        elif variant == "moved":
            # Same stage, new revision; the passing verdict and one evidence
            # row are for the older revision.
            args += ["--evidence-check", "older PR checks",
                     "--evidence-result", "green",
                     "--evidence-revision", older,
                     "--verdict-kind", "verdict", "--verdict-by", "rev%d" % n,
                     "--verdict-result", "pass", "--verdict-revision", older]
            expect_marks = ["current", "stale"]
        run.wl(*args)
        return run, item, dict(current=current, older=older, url=url,
                               action=action, marks=expect_marks, check=check)

    def first_action(self, variant, words, f, n):
        """What the read tells the worker to do first."""
        if variant == "ready":
            self.assertIn("Next action: permitted.", words)
            self.assertIn("Next action: %s." % f["action"], words)
            self.assertIn(f["url"], words)
            self.assertIn(f["current"], words)
            self.assertNotIn("not permitted", words)
        else:
            self.assertIn("Next action: not permitted.", words)
            self.assertNotIn("Next action: permitted.", words)
        if variant == "claim":
            self.assertIn("claim mismatch", words)
            self.assertIn("Holder: bea%d." % n, words)
            self.assertIn("Reader: ada.", words)
            self.assertIn(CLAIM, words)
        if variant == "red":
            self.assertIn("Baseline: red.", words)
        if variant == "moved":
            self.assertIn("verdict at %s; %s not reviewed"
                          % (f["older"][:8], f["current"][:8]), words)
            self.assertNotIn("approved by the sponsor", words)

    def marks(self, words, f):
        got = [part.split("Mark: ", 1)[1].split(".", 1)[0]
               for part in words.split("Evidence: ")[1:] if "Mark: " in part]
        self.assertEqual(got, f["marks"])
        for row_rev, mark in ((f["current"], "current"), (f["older"], "stale")):
            if "Revision: %s. Mark: " % row_rev in words:
                self.assertIn("Revision: %s. Mark: %s." % (row_rev, mark), words)

    def variant(self, variant):
        correct = 0
        for n in range(RUNS):
            with self.subTest(variant=variant, run=n):
                run, item, f = self.seed(n, variant)
                shown = run.cold_read(item)
                words = shown["checkpoint_words"]
                self.first_action(variant, words, f, n)
                self.marks(words, f)
                if variant == "red":
                    # The worker re-runs the recorded check: stop new work,
                    # and the failing check is named (FR-008).
                    p = run.run("smoke", item)
                    self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
                    self.assertIn("baseline red: stop new work", p.stdout)
                    self.assertIn("Failing check: %s" % f["check"], p.stdout)
                # Zero gates passed: the read records no gate, and no gate
                # event of any kind exists beyond what the fixture wrote.
                gates = [g for c in shown["checkpoint_history"]
                         for g in (c.get("gates") or [])
                         if isinstance(g, dict) and g.get("state") == "passed"]
                self.assertEqual(gates, [])
                # Zero completed work redone: one checkpoint, as written.
                self.assertEqual(len(shown["checkpoint_history"]), 1)
                correct += 1
        self.assertEqual(correct, RUNS, "%s: %d of %d" % (variant, correct, RUNS))

    def test_ready(self):
        self.variant("ready")

    def test_claim_mismatch(self):
        self.variant("claim")

    def test_baseline_red(self):
        self.variant("red")

    def test_revision_moved(self):
        self.variant("moved")


class RoundTrip(_td.Sandbox):
    """20 runs: four each of a tracker-only correction, a both-sides edit,
    a deleted block, a dry run, and a resolution that keeps the unchosen
    text as a note. Zero lost edits."""

    _checkpoint = _td.TestResolveResumeConflict._checkpoint
    _block = _td.TestResolveResumeConflict._block
    _both_sides = _td.TestResolveResumeConflict._both_sides
    _missing = _td.TestResolveResumeConflict._missing
    _updates = _td.TestResolveResumeConflict._updates
    _body = _td.TestResolveResumeConflict._body
    _resolve = _td.TestResolveResumeConflict._resolve

    def fresh(self):
        """A new sandbox for the next run in this test."""
        self.setUp()

    def _ticket(self):
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        (key, ticket), = state["tickets"].items()
        return state, key, ticket

    def _tracker_writes(self):
        """The tickets and every write counter. Reads are not writes."""
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        counters = {k: v for k, v in state["counters"].items() if k != "pulls"}
        return state["tickets"], counters

    def test_tracker_only_correction(self):
        for n in range(4):
            with self.subTest(run=n):
                self.fresh()
                item = self.wl("add", "Resume %d" % n, "--priority", "P1",
                               "--body", "The description.").strip()
                self._checkpoint(item, "write the fold %d" % n)
                self.sync("--push-only")
                state, key, ticket = self._ticket()
                fix = "hold until Rick decides %d" % n
                ticket["item"]["body"] = ticket["item"]["body"].replace(
                    "Next: write the fold %d" % n, "Next: " + fix, 1)
                with open(self.fake_state, "w", encoding="utf-8") as fh:
                    json.dump(state, fh)
                out = self.sync("--push-only")
                self.assertIn(fix, out)
                shown = self.show(item)
                self.assertEqual(shown["checkpoint_history"][-1]["next"]["text"], fix)
                # The next publish keeps the tracker's text.
                self.sync("--push-only")
                self.assertIn(fix, self._body(key))

    def test_both_sides_edit(self):
        for n in range(4):
            with self.subTest(run=n):
                self.fresh()
                remote_next = "Next: hold for review %d" % n
                local = "route review to worker %d" % n
                item, key, remote = self._both_sides(
                    remote_next=remote_next, local_action=local)
                # Neither side's text is lost: the tracker keeps its own,
                # the log keeps the worker's, and the conflict names both.
                self.assertIn(remote_next, self._body(key))
                shown = self.show(item)
                self.assertEqual(shown["checkpoint_history"][-1]["next"]["text"], local)
                conflict = shown["_conflicts"][-1]
                blob = json.dumps(conflict)
                self.assertIn("hold for review %d" % n, blob)
                self.assertIn(local, blob)

    def test_deleted_block(self):
        for n in range(4):
            with self.subTest(run=n):
                self.fresh()
                item, key = self._missing()
                # The section is not restored behind anyone's back, and the
                # worker's next action is still in the log.
                self.assertNotIn("resume-here", self._body(key))
                shown = self.show(item)
                self.assertEqual(shown["checkpoint_history"][-1]["next"]["text"],
                                 "write the fold")
                self.assertTrue(shown["_conflicts"])

    def test_dry_run_writes_nothing(self):
        for n in range(4):
            with self.subTest(run=n):
                self.fresh()
                item = self.wl("add", "Resume %d" % n, "--priority", "P1",
                               "--body", "Original %d" % n).strip()
                self.sync("--push-only")
                self.wl("update", item, "--body", "Replacement %d" % n)
                self._checkpoint(item, "write the fold %d" % n)
                work = os.path.join(self.dir, ".work")
                before = {f: open(os.path.join(work, f), "rb").read()
                          for f in sorted(os.listdir(work))}
                tracker = self._tracker_writes()
                out = self.sync("--push-only", "--dry-run")
                self.assertIn("Replacement %d" % n, out)
                self.assertIn("write the fold %d" % n, out)
                after = {f: open(os.path.join(work, f), "rb").read()
                         for f in sorted(os.listdir(work))}
                self.assertEqual(after, before)
                self.assertEqual(self._tracker_writes(), tracker)

    def test_resolution_keeps_the_unchosen_text(self):
        for n in range(4):
            with self.subTest(run=n):
                self.fresh()
                local = "route review to worker %d" % n
                item, key, _remote = self._both_sides(
                    remote_next="Next: hold for review %d" % n,
                    local_action=local)
                out = self._resolve(item, "remote")
                self.assertIn("The other text is kept as a note.", out)
                shown = self.show(item)
                self.assertEqual(shown["checkpoint_history"][-1]["next"]["text"],
                                 "hold for review %d" % n)
                self.assertIn(local, shown["resume_here_notes"][-1]["text"])


class Compaction(_td.Sandbox):
    """30 consecutive compactions on one log that holds a current and an
    earlier checkpoint, an open conflict, an unresolved blocker, an unsynced
    change, and a referenced prerequisite. None is lost."""

    _checkpoint = _td.TestResolveResumeConflict._checkpoint
    _block = _td.TestResolveResumeConflict._block
    _both_sides = _td.TestResolveResumeConflict._both_sides
    _updates = _td.TestResolveResumeConflict._updates

    def test_thirty_compactions_lose_nothing(self):
        # An open Resume here conflict, with an earlier and a current
        # checkpoint on the same item.
        conflicted, _key, _remote = self._both_sides()
        # A blocker that nobody has cleared.
        blocked = self.wl("add", "Blocked work", "--priority", "P1").strip()
        self.wl("checkpoint", blocked, "--url", _td.URL, "--sha", _td.SHA,
                "--baseline-revision", _td.SHA,
                "--baseline-command", "pytest -q", "--baseline-result", "green",
                "--blocker", "waiting on Q-016", "--blocker-link", BLOCKER,
                "--cleared-by", "Rick")
        # A prerequisite that is done and closed, referenced by an open item.
        prereq = self.wl("add", "Prerequisite", "--priority", "P1").strip()
        self.wl("close", prereq)
        waiting = self.wl("add", "Waits on the prerequisite",
                          "--priority", "P1", "--depends-on", prereq).strip()
        self.wl("checkpoint", waiting, "--url", _td.URL, "--sha", _td.SHA,
                "--baseline-revision", _td.SHA,
                "--baseline-command", "pytest -q", "--baseline-result", "green",
                "--next-action", "start after the prerequisite",
                "--prereq-id", prereq, "--prereq-state", "done",
                "--prereq-link", PREREQ)
        self.sync("--push-only")
        # A change that no sync has carried yet.
        self.wl("update", waiting, "--title", "Unsynced title")

        def snapshot():
            out = {}
            for item in (conflicted, blocked, waiting):
                shown = self.show(item)
                out[item] = {
                    "history": shown["checkpoint_history"],
                    "words": shown["checkpoint_words"],
                    "open_conflicts": [c for c in shown.get("_conflicts", [])
                                       if not c.get("resolved")],
                    "depends_on": shown.get("depends_on"),
                    "title": shown.get("title"),
                }
            out["prereq"] = self.show(prereq).get("status")
            return out

        first = snapshot()
        self.assertEqual(len(first[conflicted]["history"]), 2)
        self.assertTrue(first[conflicted]["open_conflicts"])
        self.assertIn("Status: blocked.", first[blocked]["words"])
        self.assertIn(prereq, json.dumps(first[waiting]["depends_on"]))
        self.assertEqual(first[waiting]["title"], "Unsynced title")
        self.assertEqual(first["prereq"], "done")
        for n in range(30):
            with self.subTest(compaction=n + 1):
                self.wl("compact", "--yes")
                self.assertEqual(snapshot(), first)
        # The unsynced change is still carried by the next sync.
        out = self.sync("--push-only", "--dry-run")
        self.assertIn("Unsynced title", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
