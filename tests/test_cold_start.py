#!/usr/bin/env python3
"""HH-S-007 / #10. Open a ticket in a fresh session and read its checkpoint.

A fresh session is a new process. Its only inputs are the work log on disk.
It does not read a transcript file and it does not call the tracker. The open
is `worklog show`. The words are `checkpoint_words`. The history is
`checkpoint_history`.

Six checks: a 20-day-old checkpoint is unchanged after compaction; earlier
checkpoints survive, including a closed item's last snapshot in the archive;
a tracker-only Next: correction is what the fresh session reads; an empty
ticket invents no next action; the read uses no transcript and no adapter;
a log of 1,000 items still opens offline within NFR-001.
"""
import datetime
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHA = "a" * 40
URL = "https://github.com/SpillwaveSolutions/wiki_ticket_sdd/commit/" + SHA
LINK = "https://github.com/SpillwaveSolutions/planning-board/issues/430"
EMPTY = "no checkpoint: ask the coordinator"
PHRASE = "TRANSCRIPT-ONLY-PHRASE-9f3c"


def _age_days(recorded_at):
    opened = datetime.datetime.now(datetime.timezone.utc)
    recorded = datetime.datetime.strptime(
        recorded_at, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=datetime.timezone.utc)
    return (opened - recorded).total_seconds() / 86400.0


def expected_words(rec):
    """Each fact sits next to its name. Order alone carries nothing."""
    nxt = rec["next"]
    if nxt.get("type") == "blocker":
        clearer = (nxt.get("cleared_by") or "").strip() or "unknown"
        action = ("Status: blocked. Blocker: %s (%s). Who can clear it: %s."
                  % (nxt["text"], nxt["link"], clearer))
    else:
        action = "Next action: %s." % nxt["text"]
    rev = rec["revision"]
    return (
        "Recorded at %s by %s. %s Revision: %s (%s). Baseline: %s. "
        "Baseline source: typed by hand. "
        "Evidence: no evidence for this revision."
        % (rec["recorded_at"], rec["recorded_by"], action,
           rev["url"], rev["sha"], rec["baseline"]["result"]))


def _no_transcript(value):
    if isinstance(value, dict):
        if "transcript" in value:
            return False
        return all(_no_transcript(v) for v in value.values())
    if isinstance(value, list):
        return all(_no_transcript(v) for v in value)
    return True


class Sandbox:
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="worklog-cold-start-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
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
        for path in (os.path.join(self.dir, "transcript.md"),
                     os.path.join(self.dir, ".work", "transcript.md")):
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(PHRASE + " the session transcript\n")

    def run_wl(self, *args, env=None):
        base = dict(os.environ)
        base["WORKLOG_NO_SESSION_WARN"] = "1"
        if env:
            base.update(env)
        return subprocess.run(
            [sys.executable, self.wl_path, "--actor", "ada", *args],
            cwd=self.dir, capture_output=True, text=True, env=base)

    def wl(self, *args, env=None):
        p = self.run_wl(*args, env=env)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return p.stdout.strip()

    def log_bytes(self):
        out = {}
        for name in ("todo.jsonl", "done.jsonl", "archive.jsonl"):
            path = os.path.join(self.dir, ".work", name)
            if os.path.exists(path):
                with open(path, "rb") as fh:
                    out[name] = fh.read()
        return out

    def show_offline(self, item):
        """Fresh process. The adapter exits if it is started. The log stays."""
        if os.path.exists(self.stamp):
            os.remove(self.stamp)
        before = self.log_bytes()
        p = self.run_wl(
            "show", item,
            env={"WORKLOG_TICKET_ADAPTER": self.adapter})
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertFalse(os.path.exists(self.stamp),
                         "show started the adapter")
        self.assertNotIn(PHRASE, p.stdout)
        self.assertEqual(self.log_bytes(), before)
        self.assertFalse(os.path.exists(self.smoke),
                         "show ran the smoke check")
        return json.loads(p.stdout)

    def checkpoint(self, item, action=None, blocker=None):
        args = [
            "checkpoint", item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA,
            "--baseline-command", "touch %s" % self.smoke,
            "--baseline-result", "green",
        ]
        if blocker:
            args += ["--blocker", blocker, "--blocker-link", LINK,
                     "--cleared-by", "bea"]
        else:
            args += ["--next-action", action]
        return self.wl(*args)

    def compact(self):
        self.wl("compact", "--yes")

    def patch_recorded_at(self, item, when):
        path = os.path.join(self.dir, ".work", "todo.jsonl")
        lines = []
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                ev = json.loads(line)
                if ev.get("item") == item and ev.get("op") == "checkpoint":
                    ev["set"]["recorded_at"] = when
                lines.append(json.dumps(ev, separators=(",", ":"),
                                        sort_keys=True))
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")

class ColdStart(Sandbox, unittest.TestCase):
    def test_checkpoint_from_20_days_ago_is_unchanged(self):
        item = self.wl("add", "Resume the ticket")
        self.checkpoint(item, action="write the fold")
        when = (datetime.datetime.now(datetime.timezone.utc)
                - datetime.timedelta(days=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.patch_recorded_at(item, when)
        before = self.show_offline(item)["checkpoint_history"][-1]
        self.compact()
        shown = self.show_offline(item)
        rec = shown["checkpoint_history"][-1]
        self.assertEqual(rec, before)
        self.assertEqual(rec["recorded_at"], when)
        self.assertGreaterEqual(_age_days(rec["recorded_at"]), 20)
        self.assertLess(_age_days(rec["recorded_at"]), 21)
        self.assertEqual(rec["recorded_by"], "ada")
        self.assertEqual(rec["next"]["text"], "write the fold")
        self.assertEqual(rec["baseline"]["revision"], SHA)
        self.assertEqual(rec["baseline"]["result"], "green")
        self.assertEqual(rec["revision"], {"url": URL, "sha": SHA})
        words = shown["checkpoint_words"]
        self.assertIn("Recorded at %s" % when, words)
        self.assertIn("Next action: write the fold.", words)
        self.assertNotIn("live", words.lower())
        self.assertEqual(words, expected_words(rec))
        self.assertTrue(_no_transcript(rec))

    def test_earlier_checkpoints_survive_compaction(self):
        item = self.wl("add", "Resume the ticket")
        self.checkpoint(item, action="draft the reader")
        self.checkpoint(item, action="write the fold")
        self.compact()
        todo = os.path.join(self.dir, ".work", "todo.jsonl")
        with open(todo, encoding="utf-8") as fh:
            ops = [json.loads(line)["op"] for line in fh if line.strip()]
        self.assertNotIn("checkpoint", ops)
        shown = self.show_offline(item)
        texts = [c["next"]["text"] for c in shown["checkpoint_history"]]
        self.assertEqual(texts, ["draft the reader", "write the fold"])
        self.assertEqual(shown["checkpoint_words"],
                         expected_words(shown["checkpoint_history"][-1]))
        self.assertIn("Next action: write the fold.", shown["checkpoint_words"])
        self.assertNotIn("draft the reader", shown["checkpoint_words"])

    def test_closed_snapshot_stays_in_the_archive(self):
        item = self.wl("add", "Resume the ticket")
        self.checkpoint(item, action="draft the reader")
        self.checkpoint(item, action="write the fold")
        self.wl("close", item)
        with open(os.path.join(self.dir, ".work", "config.yml"),
                  "w", encoding="utf-8") as fh:
            fh.write("retention:\n  task_days: 36500\n  cap: 0\n")
        self.compact()
        archive = os.path.join(self.dir, ".work", "archive.jsonl")
        self.assertTrue(os.path.isfile(archive))
        self.assertGreater(os.path.getsize(archive), 0)
        with open(archive, encoding="utf-8") as fh:
            archived = [json.loads(line) for line in fh if line.strip()]
        self.assertIn(item, {ev.get("item") for ev in archived})
        shown = self.show_offline(item)
        self.assertEqual(
            [c["next"]["text"] for c in shown["checkpoint_history"]],
            ["draft the reader", "write the fold"])
        self.checkpoint(item, action="hold until Rick decides")
        self.compact()
        self.assertTrue(os.path.isfile(archive))
        self.assertGreater(os.path.getsize(archive), 0)
        shown = self.show_offline(item)
        self.assertEqual(
            [c["next"]["text"] for c in shown["checkpoint_history"]],
            ["draft the reader", "write the fold", "hold until Rick decides"])
        self.assertIn("Next action: hold until Rick decides.",
                      shown["checkpoint_words"])

    def test_no_checkpoint_invents_no_next_action(self):
        """HH-T-007-2 / #52. HH-S-007: a ticket with no checkpoint shows
        'no checkpoint: ask the coordinator' and invents no next action.
        Design: docs/harness-handoff/design/cold-start.md."""
        item = self.wl("add", "Resume the ticket")
        self.compact()
        shown = self.show_offline(item)
        self.assertEqual(shown["checkpoint_words"], EMPTY)
        self.assertNotIn("Next action", shown["checkpoint_words"])
        self.assertNotIn("Blocker", shown["checkpoint_words"])
        self.assertNotIn("checkpoint_history", shown)
        before = self.log_bytes()
        p = self.run_wl(
            "checkpoint", item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA,
            "--baseline-command", "touch %s" % self.smoke,
            "--baseline-result", "green",
            "--next-action", "one", "--next-action", "two")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("name one next action or one blocker", p.stderr)
        self.assertEqual(self.log_bytes(), before)
        shown = self.show_offline(item)
        self.assertEqual(shown["checkpoint_words"], EMPTY)
        self.assertNotIn("checkpoint_history", shown)
        self.assertFalse(os.path.exists(self.smoke))

    def test_read_names_every_fact_and_skips_the_network(self):
        item = self.wl("add", "Resume the ticket")
        self.checkpoint(item, blocker="waiting on the board")
        shown = self.show_offline(item)
        rec = shown["checkpoint_history"][-1]
        self.assertEqual(shown["checkpoint_words"], expected_words(rec))
        self.assertIn("Blocker: waiting on the board (%s)." % LINK,
                      shown["checkpoint_words"])
        self.assertNotIn("Next action", shown["checkpoint_words"])
        self.assertNotIn("live", shown["checkpoint_words"].lower())
        self.assertTrue(_no_transcript(shown))
        self.assertNotIn("transcript", shown["checkpoint_words"])

    def test_a_log_of_1000_items_opens_offline(self):
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        import ulid
        events = []
        fixture = None
        for i in range(1000):
            iid = ulid.new()
            events.append({
                "ev": ulid.new(), "ts": "2026-11-01T00:00:00Z", "actor": "ada",
                "item": iid, "op": "create",
                "set": {"title": "item %d" % i, "status": "todo",
                        "level": "task", "kind": "feature"},
            })
            if i == 0:
                fixture = iid
                events.append({
                    "ev": ulid.new(), "ts": "2026-11-22T00:00:00Z",
                    "actor": "ada", "item": iid, "op": "checkpoint",
                    "set": {
                        "recorded_at": "2026-11-22T00:00:00Z",
                        "recorded_by": "ada",
                        "baseline": {
                            "revision": SHA, "command": "touch %s" % self.smoke,
                            "result": "green", "detail": "",
                            "ran_at": "2026-11-22T00:00:00Z",
                        },
                        "revision": {"url": URL, "sha": SHA},
                        "next": {"type": "action", "text": "write the fold",
                                 "link": "", "cleared_by": ""},
                    },
                })
        path = os.path.join(self.dir, ".work", "todo.jsonl")
        with open(path, "w", encoding="utf-8") as fh:
            for ev in events:
                fh.write(json.dumps(ev, separators=(",", ":"),
                                     sort_keys=True) + "\n")
        samples = []
        for _ in range(100):
            started = datetime.datetime.now(datetime.timezone.utc)
            shown = self.show_offline(fixture)
            elapsed = (datetime.datetime.now(datetime.timezone.utc)
                       - started).total_seconds()
            samples.append(elapsed)
            self.assertIn("Next action: write the fold.",
                          shown["checkpoint_words"])
        samples.sort()
        # Nearest rank: the 95th of 100 sorted samples is index 94.
        self.assertLessEqual(samples[94], 5.0)
        self.assertFalse(os.path.exists(self.smoke))
        self.assertFalse(os.path.exists(self.stamp))


class TrackerCorrection(Sandbox, unittest.TestCase):
    """HH-T-007-1 / #51. HH-S-007: a checkpoint written 20 days ago is shown
    unchanged, and a tracker correction synced back is what the fresh session
    reads. Design: docs/harness-handoff/design/cold-start.md.
    The empty ticket is HH-T-007-2 / #52 and is not this task."""

    def setUp(self):
        super().setUp()
        shutil.copytree(os.path.join(ROOT, "adapters"),
                        os.path.join(self.dir, "adapters"))
        self.fake_adapter = os.path.join(self.dir, "adapters", "fake", "adapter")
        self.fake_state = os.path.join(self.dir, ".fake-tracker.json")
        self.sync_env = {
            "WORKLOG_TICKET_ADAPTER": self.fake_adapter,
            "WORKLOG_FAKE_STATE": self.fake_state,
        }

    def test_a_20_day_checkpoint_survives_a_round_trip_and_compaction(self):
        item = self.wl(
            "add", "Resume the ticket", "--priority", "P1",
            "--body", "The description.", env=self.sync_env)
        self.checkpoint(item, action="draft the reader")
        self.checkpoint(item, action="write the fold")
        when = (datetime.datetime.now(datetime.timezone.utc)
                - datetime.timedelta(days=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.patch_recorded_at(item, when)
        before = self.show_offline(item)
        earlier = before["checkpoint_history"]
        self.wl("sync", "--retry-base-delay", "0", "--push-only",
                env=self.sync_env)
        back = self.wl("sync", "--retry-base-delay", "0", "--push-only",
                       env=self.sync_env)
        self.assertNotIn("hold until Rick decides", back)
        self.compact()
        shown = self.show_offline(item)
        self.assertEqual(shown["checkpoint_history"], earlier)
        rec = shown["checkpoint_history"][-1]
        self.assertEqual(rec["recorded_at"], when)
        self.assertGreaterEqual(_age_days(rec["recorded_at"]), 20)
        self.assertLess(_age_days(rec["recorded_at"]), 21)
        self.assertEqual(
            [c["next"]["text"] for c in shown["checkpoint_history"]],
            ["draft the reader", "write the fold"])
        self.assertEqual(shown["checkpoint_words"], expected_words(rec))
        self.assertIn("Next action: write the fold.", shown["checkpoint_words"])
        self.assertIn("Recorded at %s" % when, shown["checkpoint_words"])
        self.assertNotIn("live", shown["checkpoint_words"].lower())
        self.assertTrue(_no_transcript(shown))

    def test_synced_correction_is_what_the_fresh_session_reads(self):
        item = self.wl(
            "add", "Resume the ticket", "--priority", "P1",
            "--body", "The description.", env=self.sync_env)
        self.checkpoint(item, action="draft the reader")
        self.checkpoint(item, action="write the fold")
        self.wl("sync", "--retry-base-delay", "0", "--push-only",
                env=self.sync_env)
        original = self.show_offline(item)["checkpoint_history"][-1]
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        (key, ticket), = state["tickets"].items()
        body = ticket["item"]["body"]
        self.assertIn("Next: write the fold", body)
        ticket["item"]["body"] = body.replace(
            "Next: write the fold", "Next: hold until Rick decides", 1)
        with open(self.fake_state, "w", encoding="utf-8") as fh:
            json.dump(state, fh)
        out = self.wl("sync", "--retry-base-delay", "0", "--push-only",
                      env=self.sync_env)
        self.assertIn("read the tracker's next action", out)
        self.assertIn("hold until Rick decides", out)
        self.compact()
        shown = self.show_offline(item)
        words = shown["checkpoint_words"]
        self.assertIn("Next action: hold until Rick decides.", words)
        self.assertNotIn("write the fold", words)
        history = shown["checkpoint_history"]
        self.assertEqual(
            [c["next"]["text"] for c in history],
            ["draft the reader", "write the fold", "hold until Rick decides"])
        rec = history[-1]
        self.assertEqual(rec["next"]["text"], "hold until Rick decides")
        self.assertEqual(rec["recorded_by"], original["recorded_by"])
        self.assertEqual(rec["recorded_at"], original["recorded_at"])
        self.assertEqual(words, expected_words(rec))
        self.assertNotIn("live", words.lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
