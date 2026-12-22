#!/usr/bin/env python3
"""HH-S-018 / FR-018 (#21, #73, #74). A sync run reports the duplicate
tickets a race created, in the run that created them, or says that
duplicates could not be checked.

The race fixture is the Release 2 exit bar in
docs/harness-handoff/tech-docs/acceptance-fixtures.md: 50 runs of two
syncers against a fake tracker whose search lags, zero unreported
duplicates.
"""
import concurrent.futures
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_bug_412 import ROOT, Sandbox  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
import sync_dispatch  # noqa: E402

RUNS = int(os.environ.get("WORKLOG_RACE_RUNS", "50"))  # the exit bar is 50

# Wraps the fake adapter for one of two racing clones. Calls to the shared
# state file are serialized, as a tracker serializes its own writes. The
# first push waits until the other clone is about to push too, so both
# clones have listed the tracker, and seen nothing, before either creates.
RACER = """#!/usr/bin/env python3
import fcntl, os, random, subprocess, sys, time
me, other, seed, shared, fake = %r
rnd = random.Random("%%s|%%s|%%s|%%s" %% (seed, me, sys.argv[1:], os.getpid()))
if sys.argv[1] == "push":
    open(os.path.join(shared, "ready-" + me), "w").close()
    end = time.time() + 60
    while not os.path.exists(os.path.join(shared, "ready-" + other)):
        if time.time() > end:
            sys.exit("the other syncer never arrived")
        time.sleep(0.005)
time.sleep(rnd.random() * 0.08)
with open(os.path.join(shared, "lock"), "w") as fh:
    fcntl.flock(fh, fcntl.LOCK_EX)
    sys.exit(subprocess.run([sys.executable, fake] + sys.argv[1:]).returncode)
"""


def duplicate_lines(out):
    """Every indented line after the duplicate heading."""
    lines, on = [], False
    for line in out.splitlines():
        if line.startswith("duplicate tickets"):
            on = True
        elif on and not line.startswith(" "):
            break
        elif on:
            lines.append(line)
    return "\n".join(lines)


class Raced(Sandbox):
    """One item, and a way to put another clone's ticket for it on the
    tracker, hidden from this clone's opening listing."""

    def setUp(self):
        super().setUp()
        self.item = self.wl("add", "Raced", "--priority", "P1").strip()

    def fake(self, *args):
        p = subprocess.run([sys.executable, self.adapter, *args], cwd=self.dir,
                           capture_output=True, text=True, env=self.env)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return p.stdout.strip()

    def plant_hidden(self, listings=1):
        self.plant_marked(self.item, "FAKE#900", title="Raced")
        state = self.fake_state_obj()
        state["tickets"]["FAKE#900"]["hidden"] = listings
        self.write_fake(state)


class Reported(Raced):
    def test_the_run_that_lost_the_race_names_both_and_the_survivor(self):
        self.plant_hidden()
        out = self.sync("--push-only")
        self.assertEqual(self.fake("_count"), "2")
        text = duplicate_lines(out)
        self.assertIn(self.item, text)
        self.assertIn("FAKE#900 (", text)
        self.assertIn("FAKE#1 (fake://FAKE#1), open, created by this run", text)
        self.assertIn("proposed to keep: FAKE#1, because the log links the "
                      "item to it", text)
        self.assertIn("worklog dedupe --collapse-agreed", text)
        self.assertIn("merge its log before collapsing", text)
        self.assertNotIn("could not be checked", out)

    def test_nothing_is_closed_and_the_next_report_lists_it_again(self):
        self.plant_hidden()
        self.sync("--push-only")
        self.assertEqual(json.loads(self.fake("_counters"))["closes"], 0)
        out = self.sync("--push-only")
        text = duplicate_lines(out)
        self.assertIn("FAKE#900", text)
        self.assertIn("proposed to keep: FAKE#1", text)
        self.assertNotIn("created by this run", text)

    def test_the_proposal_is_what_dedupe_keeps_and_then_it_is_settled(self):
        self.plant_hidden()
        self.sync("--push-only")
        self.wl("dedupe", "--collapse-agreed")
        tickets = self.fake_state_obj()["tickets"]
        self.assertFalse(tickets["FAKE#1"]["closed"])
        self.assertTrue(tickets["FAKE#900"]["closed"])
        self.assertNotIn("duplicate tickets", self.sync("--push-only"))

    def test_a_dry_run_reports_a_standing_duplicate(self):
        self.plant_marked(self.item, "FAKE#900")
        self.plant_marked(self.item, "FAKE#901")
        out = self.sync("--dry-run")
        self.assertIn("proposed to keep: FAKE#900, because it is the earliest",
                      duplicate_lines(out))

    def test_an_open_extra_of_a_closed_item_is_not_agreed(self):
        self.plant_hidden()
        self.sync("--push-only")
        self.wl("close", self.item)
        text = duplicate_lines(self.sync("--push-only"))
        self.assertIn("FAKE#1 (", text)
        self.assertRegex(text, r"FAKE#1 \([^)]*\), closed")
        self.assertRegex(text, r"FAKE#900 \([^)]*\), open")
        self.assertIn("`worklog dedupe` leaves them", text)

    def test_one_ticket_says_nothing(self):
        out = self.sync("--push-only")
        self.assertNotIn("duplicate", out)


class NotChecked(Raced):
    """A listing that fails or cannot be trusted is said, never passed over."""

    WORDS = "duplicates could not be checked: "

    def test_the_opening_listing_fails(self):
        self.sync("--push-only")
        self.fake("_fail_next_pull", "1")
        out = self.sync("--push-only")
        self.assertIn(self.WORDS + "the tracker did not list its tickets", out)

    def test_the_listing_after_the_create_fails(self):
        # The opening listing works; the fake then fails the next pull.
        real = os.path.join(self.dir, "after-create")
        with open(real, "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\n%s %s \"$@\"; rc=$?\n"
                     "[ \"$1\" = push ] && %s %s _fail_next_pull 1\nexit $rc\n"
                     % ((sys.executable, self.adapter) * 2))
        os.chmod(real, 0o755)
        self.env["WORKLOG_TICKET_ADAPTER"] = real
        out = self.sync("--push-only")
        self.assertIn(self.WORDS + "the tracker did not list its tickets after "
                      "this run created one (exit 1)", out)

    def test_an_adapter_that_cannot_list(self):
        mute = os.path.join(self.dir, "mute")
        with open(mute, "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\n%s %s \"$@\" | sed 's/\"pull\", //'\n"
                     % (sys.executable, self.adapter))
        os.chmod(mute, 0o755)
        self.env["WORKLOG_TICKET_ADAPTER"] = mute
        out = self.sync("--push-only")
        self.assertIn(self.WORDS + "this adapter cannot list tickets", out)

    def test_a_capped_listing(self):
        capped = os.path.join(self.dir, "capped")
        with open(capped, "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\n%s %s \"$@\" | sed "
                     "'s/\"max_title\"/\"listing_cap\": 2, \"max_title\"/'\n"
                     % (sys.executable, self.adapter))
        os.chmod(capped, 0o755)
        self.sync("--push-only")
        self.assertNotIn(self.WORDS, self.sync("--push-only"))
        # One marked ticket and one without a marker fill a listing of two.
        state = self.fake_state_obj()
        state["tickets"]["FAKE#5"] = dict(state["tickets"]["FAKE#1"], marker=None)
        self.write_fake(state)
        self.env["WORKLOG_TICKET_ADAPTER"] = capped
        out = self.sync("--push-only")
        self.assertIn(self.WORDS + "the tracker lists at most 2 tickets", out)

    def test_a_line_that_does_not_parse(self):
        self.sync("--push-only")
        torn = os.path.join(self.dir, "torn")
        with open(torn, "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\n%s %s \"$@\" || exit $?\n"
                     "[ \"$1\" = pull ] && echo '{torn'\nexit 0\n"
                     % (sys.executable, self.adapter))
        os.chmod(torn, 0o755)
        self.env["WORKLOG_TICKET_ADAPTER"] = torn
        self.assertIn(self.WORDS + "1 listed ticket(s) could not be read",
                      self.sync("--push-only"))

    def dispatcher(self, **caps):
        """A dispatcher that already created one ticket, and records the
        listing it asks for."""
        d = sync_dispatch.Dispatcher(self.adapter, retry_base_delay=0)
        d.asked = []
        d.lines = ['{"external": {"key": "1"}, "id": "A"}']

        def run_adapter(*args, stdin=None):
            d.asked.append(args)
            return subprocess.CompletedProcess(args, 0, "\n".join(d.lines), "")
        d.run_adapter = run_adapter
        d.created_here = {"A": {"key": "1", "rev": "2026-12-22T12:00:00Z"}}
        return d

    def test_the_second_listing_reaches_back_to_the_opening_one(self):
        """The other ticket can be as old as the opening listing, however
        long the pushes before our first create took."""
        d = self.dispatcher()
        d.listed_at -= 3 * 3600
        self.assertEqual(d.list_after_create({"fresh_listing": True})[1], None)
        (args,) = d.asked
        self.assertEqual(args[0:2], ("pull", "--since"))
        self.assertLessEqual(args[2], "2026-12-22T08:00:00Z")
        self.assertGreater(args[2], "2026-12-22T07:50:00Z")

    def test_a_create_with_no_rev_lists_everything(self):
        d = self.dispatcher()
        d.created_here["A"]["rev"] = None
        d.list_after_create({"fresh_listing": True})
        self.assertEqual(d.asked[0][2], sync_dispatch.EPOCH)

    def test_a_capped_or_odd_second_listing_is_not_trusted(self):
        d = self.dispatcher()
        self.assertIn("at most 1 tickets", d.list_after_create({"listing_cap": 1})[1])
        d.lines.append("[1, 2]")
        self.assertIn("1 listed ticket(s) could not be read",
                      d.list_after_create({})[1])

    def test_a_listing_that_lags_longer_than_the_run_waits(self):
        self.env["WORKLOG_FAKE_NO_FRESH"] = "1"
        self.fake("_lag", "50")
        out = self.sync("--push-only")
        self.assertIn(self.WORDS + "the tracker's listing does not show FAKE#1 "
                      "yet, which this run created", out)

    def test_a_listing_that_catches_up_is_believed(self):
        self.env["WORKLOG_FAKE_NO_FRESH"] = "1"
        self.fake("_lag", "2")
        self.plant_hidden(listings=2)
        out = self.sync("--push-only")
        self.assertNotIn(self.WORDS, out)
        self.assertIn("FAKE#900", duplicate_lines(out))


class Race(unittest.TestCase):
    def one(self, seed):
        """Two clones of one log sync at once. Returns the unreported
        duplicates and how many tickets the race made."""
        rnd = random.Random(seed)
        root = tempfile.mkdtemp(prefix="worklog-race-")
        try:
            fake = os.path.join(ROOT, "adapters", "fake", "adapter")
            wl = os.path.join(ROOT, "bin", "wiki-ticket", "worklog")
            fresh = seed % 2 == 0   # half the runs have only the lagging list
            env = dict(os.environ, WORKLOG_FAKE_NO_FRESH="" if fresh else "1",
                       WORKLOG_NO_SESSION_WARN="1",
                       WORKLOG_FAKE_STATE=os.path.join(root, "tracker.json"))
            subprocess.run([sys.executable, fake, "_lag",
                            str(rnd.randint(1, 5))], env=env, check=True)
            first = os.path.join(root, "a")
            os.makedirs(os.path.join(first, ".work"))
            item = subprocess.run(
                [sys.executable, wl, "--actor", "ada", "add", "Raced"],
                cwd=first, env=env, capture_output=True, text=True,
                check=True).stdout.strip()
            shutil.copytree(first, os.path.join(root, "b"))
            procs = []
            for me, other in (("a", "b"), ("b", "a")):
                racer = os.path.join(root, "racer-" + me)
                with open(racer, "w", encoding="utf-8") as fh:
                    fh.write(RACER % ((me, other, seed, root, fake),))
                os.chmod(racer, 0o755)
                procs.append(subprocess.Popen(
                    [sys.executable, wl, "sync", "--push-only",
                     "--retry-base-delay", "0.01"],
                    cwd=os.path.join(root, me), text=True,
                    env=dict(env, WORKLOG_TICKET_ADAPTER=racer),
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE))
            outs = [p.communicate(timeout=120) for p in procs]
            for p, (out, err) in zip(procs, outs):
                if p.returncode:
                    raise AssertionError("seed %s: %s%s" % (seed, out, err))
            with open(env["WORKLOG_FAKE_STATE"], encoding="utf-8") as fh:
                keys = sorted(json.load(fh)["tickets"])
            named = [out for out, _err in outs
                     if item in duplicate_lines(out)
                     and all("%s (" % k in duplicate_lines(out) for k in keys)
                     and "proposed to keep: FAKE#" in duplicate_lines(out)]
            # A lagging list may honestly not have caught up. Silence is the
            # failure, and with a fresh list nothing but both names will do.
            said = [out for out, _err in outs
                    if "duplicates could not be checked: " in out]
            return len(keys), bool(named or (said and not fresh)), [o for o, _e in outs]
        finally:
            shutil.rmtree(root, ignore_errors=True)

    def test_fifty_races_leave_no_duplicate_unreported(self):
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            results = list(pool.map(self.one, range(RUNS)))
        self.assertEqual([n for n, _named, _outs in results], [2] * RUNS,
                         "the fixture must race: two tickets in every run")
        unreported = [(seed, outs) for seed, (_n, named, outs)
                      in enumerate(results) if not named]
        self.assertEqual(unreported, [])


if __name__ == "__main__":
    unittest.main()
