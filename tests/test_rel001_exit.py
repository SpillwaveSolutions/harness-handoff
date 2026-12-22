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
# Network disabled for the checkpoint read (NFR-003): a sitecustomize on the
# child's PYTHONPATH makes socket connect, connect_ex, create_connection,
# sendto and getaddrinfo raise in the worklog process, so a TCP connection, a
# UDP send or a DNS lookup from Python fails. Each attempt is stamped. A
# non-Python child process is not covered; the only one a read could start is
# the tracker adapter, which is an exit-on-call stub here.
NO_NET_SITE = """\
import os, socket

def _refuse(*_a, **_k):
    stamp = os.environ.get("REL001_NET_STAMP")
    if stamp:
        with open(stamp, "a") as fh:
            fh.write("connect\\n")
    raise OSError("network disabled for the cold read (NFR-003)")

socket.socket.connect = _refuse
socket.socket.connect_ex = _refuse
socket.socket.sendto = _refuse
socket.create_connection = _refuse
socket.getaddrinfo = _refuse
"""


def work_bytes(root):
    """Every file under .work, by name."""
    work = os.path.join(root, ".work")
    out = {}
    for name in sorted(os.listdir(work)):
        with open(os.path.join(work, name), "rb") as fh:
            out[name] = fh.read()
    return out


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
        self.site = os.path.join(self.dir, "no-net")
        os.makedirs(self.site)
        with open(os.path.join(self.site, "sitecustomize.py"), "w",
                  encoding="utf-8") as fh:
            fh.write(NO_NET_SITE)
        self.net_stamp = os.path.join(self.dir, "net-attempted")

    def no_net_env(self):
        path = os.environ.get("PYTHONPATH", "")
        return {"PYTHONPATH": self.site + (os.pathsep + path if path else ""),
                "REL001_NET_STAMP": self.net_stamp}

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
        return work_bytes(self.dir)

    def events(self):
        out = []
        for name in ("todo.jsonl", "done.jsonl", "archive.jsonl"):
            path = os.path.join(self.dir, ".work", name)
            if os.path.exists(path):
                with open(path, encoding="utf-8") as fh:
                    out += [json.loads(line) for line in fh if line.strip()]
        return out

    def cold_read(self, item):
        """A fresh process with no network and an adapter that fails if
        started. Returns the words and the history; checks the read wrote
        nothing and ran nothing."""
        before = self.log_bytes()
        env = dict(self.no_net_env(), WORKLOG_TICKET_ADAPTER=self.adapter)
        p = self.run("show", item, env=env)
        self.case.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.case.assertFalse(os.path.exists(self.net_stamp),
                              "the read tried the network")
        self.case.assertFalse(os.path.exists(self.stamp), "the read started the adapter")
        self.case.assertFalse(os.path.exists(self.smoke), "the read ran the smoke check")
        self.case.assertEqual(self.log_bytes(), before, "the read wrote to the log")
        return json.loads(p.stdout)


class ColdStart(unittest.TestCase):
    """Four variants, 10 runs each. Each run also carries the marking check:
    every evidence row is marked current exactly when its revision is the
    checkpoint's revision."""

    def test_the_network_block_works(self):
        """The block the cold reads rely on refuses a raw socket."""
        run = Run(self)
        probe = ("import socket\n"
                 "calls = [\n"
                 "    lambda: socket.create_connection(('127.0.0.1', 9), timeout=1),\n"
                 "    lambda: socket.socket().connect(('127.0.0.1', 9)),\n"
                 "    lambda: socket.socket(socket.AF_INET, socket.SOCK_DGRAM)"
                 ".sendto(b'x', ('127.0.0.1', 9)),\n"
                 "    lambda: socket.getaddrinfo('example.com', 443),\n"
                 "]\n"
                 "for call in calls:\n"
                 "    try:\n"
                 "        call()\n"
                 "        print('reached')\n"
                 "    except OSError as e:\n"
                 "        print('refused:', e)\n")
        env = dict(os.environ, **run.no_net_env())
        p = subprocess.run([sys.executable, "-c", probe], cwd=run.dir,
                           capture_output=True, text=True, env=env)
        self.assertEqual(
            p.stdout.count("network disabled for the cold read"), 4,
            p.stdout + p.stderr)
        self.assertNotIn("reached", p.stdout)
        with open(run.net_stamp, encoding="utf-8") as fh:
            self.assertEqual(fh.read().count("connect"), 4)

    def red_repo(self, run, n):
        """A repository whose recorded smoke check fails at its revision."""
        check = "open-the-book-%d" % n
        os.makedirs(os.path.join(run.dir, "checks"))
        with open(os.path.join(run.dir, "checks", "book.sh"), "w",
                  encoding="utf-8") as fh:
            fh.write("#!/bin/sh\ntouch %s\n"
                     "echo 'the book did not open %d' >&2\nexit 3\n"
                     % (shlex.quote(run.smoke), n))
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
        if variant in ("claim", "red"):
            # Marking: an extra row for the older revision, placed first in
            # odd runs and last in even runs, so marks cannot follow position.
            stale = ["--evidence-check", "older PR checks",
                     "--evidence-result", "green",
                     "--evidence-revision", older]
            i = args.index("--evidence-check")
            if n % 2:
                args[i:i] = stale
                expect_marks = ["stale", "current"]
            else:
                args += stale
                expect_marks = ["current", "stale"]
        if variant == "claim":
            i = args.index("--claim-holder")
            args[i + 1] = "bea%d" % n
            i = args.index("--claim-match")
            args[i + 1] = "false"
        elif variant == "red":
            i = args.index("--baseline-result")
            args[i + 1] = "red"
        elif variant == "moved":
            # The acceptance doc's setup: green baseline, same stage, new
            # revision, and a passing verdict only for the older revision.
            # Every evidence row is current.
            args += ["--verdict-kind", "verdict", "--verdict-by", "rev%d" % n,
                     "--verdict-result", "pass", "--verdict-revision", older]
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
        elif variant in ("claim", "red"):
            self.assertIn("Next action: not permitted.", words)
            self.assertNotIn("Next action: permitted.", words)
        if variant == "claim":
            self.assertIn("claim mismatch", words)
            self.assertIn("Holder: bea%d." % n, words)
            self.assertIn("Reader: ada.", words)
            self.assertIn(CLAIM, words)
        if variant == "red":
            # The words say red; the failing check is named by the re-run
            # (`worklog smoke`, FR-008), asserted in variant().
            self.assertIn("Baseline: red.", words)
        if variant == "moved":
            # The exit is that the old verdict is not treated as covering the
            # new revision: the words say the new revision is not reviewed.
            # The sponsor decided (2026-12-22, #213) that this warns and does
            # not block, so the next action stays permitted.
            self.assertIn("Next action: permitted.", words)
            self.assertNotIn("not permitted", words)
            self.assertIn("verdict at %s; %s not reviewed"
                          % (f["older"][:8], f["current"][:8]), words)
            self.assertNotIn("approved by the sponsor", words)
            self.assertNotIn("%s reviewed" % f["current"][:8],
                             words.replace("%s not reviewed" % f["current"][:8], ""))

    def marks(self, words, f):
        got = [part.split("Mark: ", 1)[1].split(".", 1)[0]
               for part in words.split("Evidence: ")[1:] if "Mark: " in part]
        self.assertEqual(got, f["marks"])
        self.assertIn("Revision: %s. Mark: current." % f["current"], words)
        self.assertNotIn("Revision: %s. Mark: stale." % f["current"], words)
        # The words list the rows in the order they were written.
        rows = [part.split("Revision: ", 1)[1].split(".", 1)[0]
                for part in words.split("Evidence: ")[1:]]
        want = [f["current"] if m == "current" else f["older"] for m in f["marks"]]
        self.assertEqual(rows, want)
        if "stale" in f["marks"]:
            self.assertIn("Revision: %s. Mark: stale." % f["older"], words)
            self.assertNotIn("Revision: %s. Mark: current." % f["older"], words)
        else:
            self.assertNotIn(f["older"], words)

    def variant(self, variant):
        # Every run must pass: 10 of 10 is deliberately stricter than the
        # doc's 9 of 10, because a product read has no reason to vary.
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
                    # The stamp proves the cold read above would have
                    # caught a smoke run in this variant too.
                    self.assertTrue(os.path.exists(run.smoke),
                                    "the smoke check did not run")
                # Zero gates passed: no event anywhere in the log records a
                # gate, so none can be passed. (The fixture writes no gate.)
                events = run.events()
                self.assertFalse(
                    [e for e in events if "gate" in json.dumps(e.get("set", {}))],
                    "a gate was recorded")
                for c in shown["checkpoint_history"]:
                    self.assertFalse(c.get("gates"))
                # Zero completed work redone. A stand-in: product reads cannot
                # redo work, so this checks the log holds exactly what the
                # fixture wrote (one create, one checkpoint) and no close.
                self.assertEqual(sorted(e["op"] for e in events),
                                 ["checkpoint", "create"])
                self.assertEqual(len(shown["checkpoint_history"]), 1)

    def test_ready(self):
        self.variant("ready")

    def test_claim_mismatch(self):
        self.variant("claim")

    def test_baseline_red(self):
        self.variant("red")

    def test_revision_moved(self):
        self.variant("moved")

    def test_negative_control_pending_gate_and_finished_work(self):
        """The "zero gates passed" and "zero work redone" checks only mean
        something if a read could get them wrong. Here a gate is pending and
        one step is already done: the read shows the gate as pending, writes
        no gate event, and points at the remaining step, not the done one."""
        for n in range(RUNS):
            with self.subTest(run=n):
                run = Run(self)
                done = run.wl("add", "Fold step %d" % n)
                run.wl("close", done)
                item = run.wl("add", "Resume ticket %d" % n)
                current = sha("control", n)
                gate = "https://github.com/SpillwaveSolutions/harness-handoff/pull/%d" % (300 + n)
                run.wl("checkpoint", item, "--url", REPO + current,
                       "--sha", current, "--baseline-revision", current,
                       "--baseline-command", "touch %s" % run.smoke,
                       "--baseline-result", "green",
                       "--next-action", "write fold step %d" % (n + 1),
                       "--claim-holder", "ada", "--claim-reader", "ada",
                       "--claim-match", "true", "--claim-link", CLAIM,
                       "--claim-as-of", "09:%02d" % n,
                       "--prereq-id", done, "--prereq-state", "done",
                       "--prereq-link", PREREQ,
                       "--gate-name", "review of step %d" % n,
                       "--gate-link", gate, "--gate-as-of", "09:%02d" % n)
                before = [e for e in run.events() if "gate" in json.dumps(e.get("set", {}))]
                self.assertEqual(len(before), 1)
                shown = run.cold_read(item)
                words = shown["checkpoint_words"]
                self.assertIn("gate pending: review of step %d" % n, words)
                self.assertIn(gate, words)
                self.assertIn("Next action: not permitted.", words)
                self.assertNotIn("gate passed", words)
                after = [e for e in run.events() if "gate" in json.dumps(e.get("set", {}))]
                self.assertEqual(after, before)
                # The remaining step is named; the finished one is not redone.
                self.assertIn("Next action: write fold step %d." % (n + 1), words)
                self.assertNotIn("Next action: write fold step %d." % n, words)
                self.assertEqual(run.wl("show", done) and
                                 json.loads(run.wl("show", done))["status"], "done")


class RoundTrip(_td.ResumeConflictHelpers, _td.Sandbox):
    """20 runs: four each of a tracker-only correction, a both-sides edit,
    a deleted block, a dry run, and a resolution that keeps the unchosen
    text as a note. Zero lost edits."""

    def fresh(self):
        """A new sandbox for the next run in this test."""
        self.setUp()

    def _ticket(self):
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        (key, ticket), = state["tickets"].items()
        return state, key, ticket

    def _work_bytes(self):
        return work_bytes(self.dir)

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
                desc = "The description %d." % n
                action = "write the fold %d" % n
                item = self.wl("add", "Resume %d" % n, "--priority", "P1",
                               "--body", desc).strip()
                self._checkpoint(item, action)
                self.sync("--push-only")
                state, key, ticket = self._ticket()
                self.assertIn("resume-here", ticket["item"]["body"])
                ticket["item"]["body"] = desc
                with open(self.fake_state, "w", encoding="utf-8") as fh:
                    json.dump(state, fh)
                out = self.sync("--push-only")
                self.assertIn("conflict: Resume here", out)
                self.assertIn("The Resume here section is missing.", out)
                # The section is not restored behind anyone's back, the
                # tracker's own text stays, and the worker's next action is
                # still in the log.
                body = self._body(key)
                self.assertNotIn("resume-here", body)
                self.assertIn(desc, body)
                shown = self.show(item)
                self.assertEqual(shown["checkpoint_history"][-1]["next"]["text"],
                                 action)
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
                before = self._work_bytes()
                tracker = self._tracker_writes()
                out = self.sync("--push-only", "--dry-run")
                self.assertIn("Replacement %d" % n, out)
                self.assertIn("write the fold %d" % n, out)
                self.assertEqual(self._work_bytes(), before)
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


class Compaction(_td.ResumeConflictHelpers, _td.Sandbox):
    """30 consecutive compactions on one log that holds a current and an
    earlier checkpoint, an open conflict, an unresolved blocker, an unsynced
    change, and a referenced prerequisite. None is lost."""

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
        # A spare item takes one new event before every pass, so each of the
        # 30 compactions has fresh work to fold, not only the first.
        spare = self.wl("add", "Spare", "--priority", "P3").strip()
        todo = os.path.join(self.dir, ".work", "todo.jsonl")

        def spare_events(raw):
            return sum(1 for line in raw.decode().splitlines()
                       if line.strip() and json.loads(line).get("item") == spare)
        for n in range(30):
            with self.subTest(compaction=n + 1):
                self.wl("update", spare, "--title", "Spare pass %d" % (n + 1))
                with open(todo, "rb") as fh:
                    before = fh.read()
                self.wl("compact", "--yes")
                # The pass folds the spare item's two events into one.
                self.assertEqual(spare_events(before), 2)
                with open(todo, "rb") as fh:
                    self.assertEqual(spare_events(fh.read()), 1,
                                     "compaction %d did no work" % (n + 1))
                self.assertEqual(snapshot(), first)
                self.assertEqual(self.show(spare)["title"],
                                 "Spare pass %d" % (n + 1))
        # The unsynced change is still carried by the next sync.
        out = self.sync("--push-only", "--dry-run")
        self.assertIn("Unsynced title", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
