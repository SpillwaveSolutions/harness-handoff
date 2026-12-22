#!/usr/bin/env python3
"""Dispatcher invariant tests (typed-adapter-contract plan §7.1–7.5), run
against the fake adapter in sandbox repos — no network, no live tracker.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FUTURE_REV = "2030-01-01T00:00:00.000000Z"


class Sandbox(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="worklog-dispatch-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        shutil.copytree(os.path.join(ROOT, "bin"), os.path.join(self.dir, "bin"))
        shutil.copytree(os.path.join(ROOT, "adapters"),
                        os.path.join(self.dir, "adapters"))
        os.makedirs(os.path.join(self.dir, ".work"))
        self.adapter = os.path.join(self.dir, "adapters", "fake", "adapter")
        self.fake_state = os.path.join(self.dir, ".fake-tracker.json")
        self.env = dict(os.environ,
                        WORKLOG_TICKET_ADAPTER=self.adapter,
                        WORKLOG_FAKE_STATE=self.fake_state)

    def run_wl(self, *args, env=None):
        return subprocess.run(
            [sys.executable, os.path.join(self.dir, "bin", "wiki-ticket", "worklog"), *args],
            cwd=self.dir, capture_output=True, text=True, env=env or self.env)

    def wl(self, *args):
        p = self.run_wl(*args)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return p.stdout

    def sync(self, *args):
        return self.wl("sync", "--retry-base-delay", "0", *args)

    def fake(self, *args):
        p = subprocess.run([sys.executable, self.adapter, *args],
                           cwd=self.dir, capture_output=True, text=True,
                           env=self.env)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return p.stdout.strip()

    def edit_remote(self, mutate):
        """Direct state-file edit of the single fake ticket + rev bump —
        a change made 'in the tracker', invisible to the dispatcher."""
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        (key,) = state["tickets"]
        mutate(state["tickets"][key])
        state["tickets"][key]["rev"] = FUTURE_REV
        with open(self.fake_state, "w", encoding="utf-8") as fh:
            json.dump(state, fh)
        return key

    def log_events(self):
        with open(os.path.join(self.dir, ".work", "todo.jsonl"),
                  encoding="utf-8") as fh:
            return [json.loads(l) for l in fh.read().splitlines() if l.strip()]

    def ingest_events(self):
        return [e for e in self.log_events() if "src" in e]

    def show(self, item):
        return json.loads(self.wl("show", item))

    def cursor(self, system="fake"):
        path = os.path.join(self.dir, ".work", "sync-state.json")
        with open(path, encoding="utf-8") as fh:
            return json.load(fh).get("cursors", {}).get(system)

    def set_cursor(self, value, system="fake"):
        path = os.path.join(self.dir, ".work", "sync-state.json")
        with open(path, encoding="utf-8") as fh:
            st = json.load(fh)
        st.setdefault("cursors", {})[system] = value
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(st, fh)


class TestIdempotency(Sandbox):
    def test_push_twice_same_ulid_is_one_ticket(self):
        self.wl("add", "Sync me", "--priority", "P1")
        self.sync("--push-only")
        self.sync("--push-only")  # hash unchanged -> skipped, never a 2nd create
        self.assertEqual(self.fake("_count"), "1")
        self.assertEqual(json.loads(self.fake("_counters"))["creates"], 1)

    def test_retry_after_transient_does_not_duplicate(self):
        self.wl("add", "Rate limited", "--priority", "P1")
        self.fake("_fail_next", "4")
        self.sync("--push-only")
        self.assertEqual(self.fake("_count"), "1")
        self.assertEqual(json.loads(self.fake("_counters"))["creates"], 1)


class TestCapabilitiesGate(Sandbox):
    def test_malformed_capabilities_rejected_before_push(self):
        self.wl("add", "Never pushed", "--priority", "P1")
        bad = os.path.join(self.dir, "bad-adapter")
        with open(bad, "w", encoding="utf-8") as fh:
            fh.write('#!/bin/sh\n'
                     'if [ "$1" = capabilities ]; then\n'
                     '  echo \'{"system":"x"}\'\n  exit 0\nfi\nexit 1\n')
        os.chmod(bad, 0o755)
        p = self.run_wl("sync", "--retry-base-delay", "0",
                        env=dict(self.env, WORKLOG_TICKET_ADAPTER=bad))
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("supports", p.stderr)
        self.assertEqual(self.fake("_count"), "0")  # nothing pushed


class TestTypeDegrade(Sandbox):
    def test_no_epic_type_degrades(self):
        item = self.wl("add", "Big rock", "--type", "epic", "--priority", "P1").strip()
        out = self.sync("--push-only")
        self.assertIn("epic mapped to story", out)
        with open(self.fake_state, encoding="utf-8") as fh:
            (ticket,) = json.load(fh)["tickets"].values()
        self.assertEqual(ticket["item"]["type"], "story")
        self.assertEqual(self.show(item)["level"], "epic")  # local item untouched


class TestConflict(Sandbox):
    def test_both_sides_changed_records_conflict(self):
        item = self.wl("add", "Contested", "--priority", "P1").strip()
        self.sync("--push-only")
        self.edit_remote(lambda t: t["item"].__setitem__("title", "Remote title"))
        self.wl("update", item, "--title", "Local title")
        self.sync("--pull-only")
        conflicts = [e for e in self.log_events() if e["op"] == "conflict"]
        self.assertEqual(len(conflicts), 1, self.log_events())
        self.assertEqual(conflicts[0]["set"]["field"], "title")
        self.assertEqual(conflicts[0]["set"]["remote"], "Remote title")
        self.assertEqual(self.show(item)["title"], "Local title")  # report policy


class TestLocalOnly(Sandbox):
    def test_missing_adapter_is_local_only(self):
        env = {k: v for k, v in self.env.items() if k != "WORKLOG_TICKET_ADAPTER"}
        p = self.run_wl("sync", env=env)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("local-only", p.stdout)


class TestPull(Sandbox):
    def test_echo_suppression(self):
        self.wl("add", "Echo", "--priority", "P1")
        self.sync("--push-only")
        self.sync("--pull-only")  # no remote change: our own push comes back
        self.assertEqual(self.ingest_events(), [])
        self.assertEqual([e for e in self.log_events() if e["op"] == "conflict"], [])

    def test_pull_ingests_remote_taxonomy_change(self):
        # worklog 01KXY8V5WZ: level/kind/milestone missing from the
        # dispatcher's INGEST_FIELDS silently dropped remote taxonomy edits.
        item = self.wl("add", "Retagged remotely", "--level", "task",
                       "--priority", "P1").strip()
        self.sync("--push-only")
        self.edit_remote(lambda t: t["item"].update(
            {"level": "story", "kind": "bug", "milestone": "v9.9.9"}))
        self.sync("--pull-only")
        shown = self.show(item)
        self.assertEqual(shown["level"], "story")
        self.assertEqual(shown["kind"], "bug")
        self.assertEqual(shown["milestone"], "v9.9.9")

    def test_pull_ingests_remote_change_with_deterministic_ev(self):
        item = self.wl("add", "Renamed remotely", "--priority", "P1").strip()
        self.sync("--push-only")
        self.edit_remote(lambda t: t["item"].__setitem__("title", "Remote title"))
        self.sync("--pull-only")
        self.sync("--pull-only")  # same remote change again, e.g. another poll
        evs = {e["ev"] for e in self.ingest_events()}
        self.assertEqual(len(evs), 1, self.ingest_events())
        self.assertEqual(self.show(item)["title"], "Remote title")

    def test_failed_ingest_does_not_advance_cursor(self):
        """A remote edit whose ingest fails must be retried next poll, not
        skipped until the ticket changes again."""
        item = self.wl("add", "Cursor hold", "--priority", "P1").strip()
        self.sync("--push-only")
        self.sync("--pull-only")
        before = self.cursor()
        self.assertIsNotNone(before)
        self.edit_remote(lambda t: t["item"].__setitem__("body", "x" * 3000))
        p = self.run_wl("sync", "--retry-base-delay", "0", "--pull-only")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.cursor(), before, p.stdout + p.stderr)
        self.assertIn("held", (p.stdout + p.stderr).lower())
        # Repair the remote and the same rev-or-later edit is picked up.
        self.edit_remote(lambda t: t["item"].__setitem__("body", "ok"))
        self.sync("--pull-only")
        self.assertEqual(self.show(item).get("body"), "ok")

    def test_keys_pulls_even_when_since_cursor_is_ahead(self):
        item = self.wl("add", "Keyed", "--priority", "P1").strip()
        self.sync("--push-only")
        self.set_cursor(FUTURE_REV)
        self.edit_remote(lambda t: t["item"].__setitem__("title", "From keys"))
        self.sync("--pull-only", "--keys", "FAKE#1")
        self.assertEqual(self.show(item)["title"], "From keys")
        # Point query must not rewind or advance the since cursor.
        self.assertEqual(self.cursor(), FUTURE_REV)


class TestTicketEnv(Sandbox):
    def test_dispatcher_exports_project_from_config(self):
        with open(os.path.join(self.dir, ".work", "config.yml"), "w",
                  encoding="utf-8") as fh:
            fh.write("ticketing:\n  system: github\n  project: acme/proj\n")
        probe = os.path.join(self.dir, "probe-adapter")
        with open(probe, "w", encoding="utf-8") as fh:
            fh.write(
                "#!/bin/sh\n"
                'if [ "$1" = capabilities ]; then\n'
                '  printf \'{"system":"github","supports":["pull"],'
                '"types":{"task":"Issue"},'
                '"marker":{"style":"html","template":"x{ulid}"},'
                '"fields":{},"max_title":1}\\n\'\n'
                "  exit 0\n"
                "fi\n"
                'echo "PROJECT=$WORKLOG_TICKET_PROJECT" >&2\n'
                "exit 0\n")
        os.chmod(probe, 0o755)
        env = {k: v for k, v in self.env.items()
               if k not in ("WORKLOG_TICKET_PROJECT", "WORKLOG_TICKET_SYSTEM")}
        env["WORKLOG_TICKET_ADAPTER"] = probe
        p = self.run_wl("sync", "--retry-base-delay", "0", "--pull-only", env=env)
        self.assertIn("PROJECT=acme/proj", p.stderr)


class TestCloseSyncsFields(Sandbox):
    def test_reclassify_then_close_survives_pull(self):
        # worklog 01KY129S: close pushed only key+resolution, leaving remote
        # taxonomy labels stale; the close echo then re-ingested the stale
        # kind over the local reclassify. Dirty close now updates first.
        item = self.wl("add", "Reclass then close", "--level", "task",
                       "--priority", "P1").strip()
        self.sync("--push-only")
        self.wl("update", item, "--kind", "bug")
        self.wl("close", item, "--resolution", "fixed")
        self.sync("--push-only")
        self.sync("--pull-only")
        shown = self.show(item)
        self.assertEqual(shown["kind"], "bug")
        self.assertEqual(shown["status"], "done")
        self.assertEqual(self.ingest_events(), [])  # echo, not a remote edit


class TestSchemaMirror(unittest.TestCase):
    def test_embedded_capabilities_schema_matches_file(self):
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        import sync_dispatch
        with open(os.path.join(ROOT, "schema", "capabilities.schema.json"),
                  encoding="utf-8") as fh:
            self.assertEqual(sync_dispatch.CAPABILITIES_SCHEMA, json.load(fh),
                             "bin/wiki-ticket/sync_dispatch.py CAPABILITIES_SCHEMA must "
                             "mirror schema/capabilities.schema.json")


class TestCloseNeverPushed(Sandbox):
    def test_closed_item_forced_into_scope_creates_then_closes(self):
        # worklog 01KYAKH3: an item created and closed locally without ever
        # being pushed has no external key. Forcing it into scope via
        # --keys crashed with KeyError('key') in the closed-item branch,
        # which assumed a key already existed. It must create the ticket
        # first, then close it.
        item = self.wl("add", "Closed before ever pushed", "--priority", "P1").strip()
        self.wl("close", item, "--resolution", "fixed")
        out = self.sync("--push-only", "--keys", item)
        self.assertNotIn("Traceback", out)
        self.assertEqual(self.fake("_count"), "1", out)
        shown = self.show(item)
        self.assertEqual(shown["external"]["system"], "fake")
        self.assertIn("key", shown["external"])
        with open(self.fake_state, encoding="utf-8") as fh:
            (ticket,) = json.load(fh)["tickets"].values()
        self.assertTrue(ticket["closed"])


class TestOrphanNeverPushed(Sandbox):
    def test_orphan_and_titleless_items_are_drift_not_tickets(self):
        # A fold orphan is an event whose item has no create. The CLI can no
        # longer mint one (worklog 01KYA99TVC gave update/close prefix
        # resolution), but a git merge still can: an update event arriving
        # from another machine ahead of its create. Write that event raw.
        with open(os.path.join(self.dir, ".work", "todo.jsonl"), "a",
                  encoding="utf-8") as fh:
            fh.write(json.dumps({
                "ev": "01ZZZZZZZZZZZZZZZZZZZZZZZY", "ts": "2026-07-27T00:00:00Z",
                "actor": "other-machine", "item": "01ZZZZZZZZZZZZZZZZZZZZZZZZ",
                "op": "update", "add": {"labels": ["oops"]}}) + "\n")
        out = self.sync("--push-only")
        self.assertEqual(self.fake("_count"), "0", out)
        self.assertIn("orphan/untitled item skipped", out)


class TestOneOwnerPerKey(Sandbox):
    """github#226: two items owned one ticket, sync pushed both, and the
    cancelled duplicate marked a live P0 ticket Done. Hand-repairing the
    ticket did not hold because the next sync rewrote the damage."""

    def link_dup(self, item, key, system="fake"):
        """Manufacture the duplicate. `link` refuses it now, so go through
        --force — which is also how a git union merge of two branches that
        each linked the same key ends up looking.

        Deliberately NOT a hand-written JSONL line with a fabricated `ev`:
        the fold orders by `ev`, so a synthetic high one sorts after a real
        later `unlink` and silently swallows it."""
        self.wl("link", item, "--system", system, "--key", key, "--force")

    def tickets(self):
        with open(self.fake_state, encoding="utf-8") as fh:
            return json.load(fh)["tickets"]

    def contested(self):
        """Item A owns a real ticket; B is then pointed at the same key.

        B is added AFTER the sync so it never files a ticket of its own —
        that is the reported shape: a plan-capture phantom that someone
        'fixes' by linking it to the ticket it appears to duplicate."""
        a = self.wl("add", "The real ticket", "--priority", "P1").strip()
        self.sync("--push-only")                       # A creates FAKE#1
        b = self.wl("add", "The phantom duplicate", "--priority", "P1").strip()
        self.link_dup(b, "FAKE#1")
        return a, b

    def test_contested_ticket_is_never_pushed(self):
        a, b = self.contested()
        # B's title would otherwise overwrite the ticket's.
        self.wl("update", b, "--priority", "P0")
        p = self.run_wl("sync", "--retry-base-delay", "0", "--push-only")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        out = p.stdout + p.stderr
        self.assertIn(a, out)
        self.assertIn(b, out)
        self.assertIn("worklog unlink", out)
        self.assertEqual(json.loads(self.fake("_counters"))["updates"], 0)
        self.assertEqual(self.tickets()["FAKE#1"]["item"]["title"],
                         "The real ticket")

    def test_contested_ticket_is_not_closed_by_a_cancelled_claimant(self):
        """The exact #226 damage. The closed branch is separate code from the
        create/update path, so a guard at the discriminator would miss it."""
        a, b = self.contested()
        self.wl("close", b, "--status", "cancelled", "--resolution", "duplicate")
        p = self.run_wl("sync", "--retry-base-delay", "0", "--push-only")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertFalse(self.tickets()["FAKE#1"]["closed"],
                         "a cancelled duplicate closed the real ticket")
        self.assertEqual(json.loads(self.fake("_counters"))["closes"], 0)

    def test_healthy_items_in_the_same_run_still_push(self):
        # Skip-the-colliders, not refuse-the-run: a repo with one bad pair is
        # not hard-blocked.
        self.contested()
        self.wl("add", "Unrelated work", "--priority", "P1")
        p = self.run_wl("sync", "--retry-base-delay", "0", "--push-only")
        self.assertEqual(p.returncode, 1)
        self.assertEqual(self.fake("_count"), "2", p.stdout + p.stderr)

    def test_dry_run_also_fails(self):
        # `--dry-run` reporting 0 creates is the documented migration
        # acceptance gate; a gate that cannot see a duplicate is not a gate.
        self.contested()
        p = self.run_wl("sync", "--retry-base-delay", "0", "--push-only",
                        "--dry-run")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("claimed by more than one item", p.stdout + p.stderr)

    def test_report_is_dry_run_alias(self):
        """post-merge CI and spec §10.5 say `sync --report`. The CLI only
        shipped --dry-run; every merge's report step failed, masked by
        continue-on-error."""
        self.contested()
        p = self.run_wl("sync", "--retry-base-delay", "0", "--push-only",
                        "--report")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("claimed by more than one item", p.stdout + p.stderr)
        help_out = self.run_wl("sync", "--help").stdout
        self.assertIn("--report", help_out)

    def test_unlink_frees_the_ticket_and_the_survivor_repushes(self):
        """The repair, end to end — and the reason last_pushed_key exists:
        `external` is not in HASH_FIELDS, so nothing here is content-dirty."""
        a, b = self.contested()
        self.wl("close", b, "--status", "cancelled", "--resolution", "duplicate")
        self.wl("unlink", b)
        out = self.sync("--push-only")            # exits 0 again
        self.assertEqual(self.fake("_count"), "1", out)   # b filed no ticket
        self.assertFalse(self.tickets()["FAKE#1"]["closed"])

    def test_unlinked_open_item_re_enters_scope(self):
        """Without last_pushed_key an unlink is a silent no-op at sync time:
        the content hash is unchanged, so the item stays out of scope."""
        item = self.wl("add", "Mislinked", "--priority", "P1").strip()
        self.sync("--push-only")
        self.assertEqual(self.fake("_count"), "1")
        self.wl("unlink", item)
        out = self.sync("--push-only")            # no field edits at all
        self.assertEqual(self.fake("_count"), "2", out)

    def test_auto_link_after_create_is_never_blocked(self):
        """The dispatcher records a key the tracker just minted. If the guard
        could stop it, sync would die between "remote created" and "link
        recorded" — and the next run would file a SECOND live ticket."""
        squatter = self.wl("add", "Squatting on FAKE#1", "--priority", "P1").strip()
        self.link_dup(squatter, "FAKE#1")
        self.wl("add", "Files the real FAKE#1", "--priority", "P1")
        p = self.run_wl("sync", "--retry-base-delay", "0", "--push-only")
        self.assertNotIn("Traceback", p.stdout + p.stderr)
        self.assertEqual(self.fake("_count"), "1", p.stdout + p.stderr)
        # The link was recorded, so the next run updates rather than
        # re-creating. Two owners now, which the next run refuses — loudly.
        linked = [i for i in json.loads(self.wl("fold"))
                  if (i.get("external") or {}).get("key") == "FAKE#1"]
        self.assertEqual(len(linked), 2, "created a ticket without recording it")



class TestOverwriteReporting(Sandbox):
    """#238: 'updated 2' said nothing about a live ticket's title or state
    being replaced. In the reported incident that line would have caught the
    damage on the first run instead of the third."""

    def _linked_item(self, title="Original title"):
        iid = self.wl("add", title, "--priority", "P1").strip()
        self.sync("--push-only")          # creates + links the ticket
        return iid

    def test_a_replaced_title_is_named_before_and_after(self):
        iid = self._linked_item("Original title")
        self.wl("update", iid, "--title", "Replacement title")
        out = self.sync("--push-only")
        self.assertIn("overwrote live ticket fields", out)
        self.assertIn("Original title", out)
        self.assertIn("Replacement title", out)

    def test_the_report_names_the_field_that_changed(self):
        iid = self._linked_item()
        self.wl("update", iid, "--priority", "P3")
        out = self.sync("--push-only")
        self.assertIn("priority", out)

    def test_an_unchanged_ticket_reports_no_overwrite(self):
        """Must not cry wolf: a push that changes nothing a reader sees."""
        self._linked_item()
        out = self.sync("--push-only")
        self.assertNotIn("overwrote live ticket fields", out)

    def test_dry_run_shows_what_would_be_replaced(self):
        """The most valuable case — visible while still hypothetical."""
        iid = self._linked_item("Before")
        self.wl("update", iid, "--title", "After")
        out = self.sync("--push-only", "--dry-run")
        self.assertIn("overwrote live ticket fields", out)
        self.assertIn("Before", out)
        self.assertIn("After", out)

    def test_the_read_cost_is_reported(self):
        """The ticket called the extra read 'a real cost worth measuring'."""
        iid = self._linked_item()
        self.wl("update", iid, "--title", "Changed")
        out = self.sync("--push-only")
        self.assertRegex(out, r"read \d+ ticket.* in \d+\.\d+s")

    def test_dry_run_reports_overwrites_on_the_CLOSE_path_too(self):
        """01KZ31DG: a close is not always only a close.

        A dirty item pushes its final shape before closing, and that push can
        rewrite fields on a ticket somebody else filed. The dry run returned
        early on the close path, so it printed `would close FAKE#1` and said
        nothing about the title it was about to replace -- silent in exactly
        the case an operator is least expecting a field write. This is the
        shape of the incident that renamed another reporter's issue.
        """
        iid = self._linked_item("Reporter's own title")
        self.wl("update", iid, "--title", "Our replacement title")
        self.wl("close", iid, "--status", "done")
        out = self.sync("--push-only", "--dry-run")
        self.assertIn("would close", out, "still a close, not an update")
        self.assertIn("overwrote live ticket fields", out)
        self.assertIn("Reporter's own title", out)
        self.assertIn("Our replacement title", out)

    def test_a_plain_close_still_names_the_status_it_writes(self):
        """There is no such thing as a close that writes nothing: closing an
        item moves `status`, and that is a live remote field like any other.
        Reporting it is not crying wolf -- the remote may have been set to
        something else by somebody else, and this names what replaces it."""
        iid = self._linked_item("Unchanged")
        self.wl("close", iid, "--status", "done")
        out = self.sync("--push-only", "--dry-run")
        self.assertIn("would close", out)
        self.assertRegex(out, r"status: 'todo' -> 'done'")

    def test_one_batched_read_covers_many_tickets(self):
        """Not one read per updated ticket: the cost the ticket flagged is
        per RUN, which is what makes it affordable."""
        ids = [self._linked_item(f"Item {n}") for n in range(3)]
        for n, iid in enumerate(ids):
            self.wl("update", iid, "--title", f"Renamed {n}")
        out = self.sync("--push-only")
        self.assertIn("read 3 tickets", out)
        for n in range(3):
            self.assertIn(f"Renamed {n}", out)

    def test_close_that_also_rewrites_fields_is_reported(self):
        """The update-then-close path is the one that marked the reported
        ticket Done."""
        iid = self._linked_item("Live work")
        self.wl("update", iid, "--title", "Renamed then closed")
        self.wl("close", iid, "--status", "done")
        out = self.sync("--push-only")
        self.assertIn("Live work", out)


SHA = "a" * 40
URL = "https://github.com/SpillwaveSolutions/wiki_ticket_sdd/commit/" + SHA


class TestPreviewReplacedFields(Sandbox):
    """HH-T-006-1 / #49. HH-S-006 first acceptance bullet: a dry run names
    the ticket text that would change, with before and after, and writes
    nothing. The Resume here section is named the same way.
    Design: docs/harness-handoff/design/resume-here-sync.md."""

    def test_dry_run_names_ticket_text_and_resume_here(self):
        item = self.wl(
            "add", "Resume the ticket", "--priority", "P1",
            "--body", "Original description").strip()
        self.sync("--push-only")
        with open(self.fake_state, encoding="utf-8") as fh:
            remote = json.load(fh)
        (ticket,) = remote["tickets"].values()
        self.assertEqual(ticket["item"]["body"], "Original description")
        self.assertEqual(remote["counters"]["updates"], 0)
        self.wl("update", item, "--body", "Replacement description")
        self.wl(
            "checkpoint", item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "write the fold")
        log_path = os.path.join(self.dir, ".work", "todo.jsonl")
        with open(log_path, encoding="utf-8") as fh:
            before_log = fh.read()
        out = self.sync("--push-only", "--dry-run")
        self.assertIn("ticket text:", out)
        self.assertIn("Original description", out)
        self.assertIn("Replacement description", out)
        self.assertIn("Resume here:", out)
        self.assertIn("write the fold", out)
        self.assertIn("->", out)
        with open(self.fake_state, encoding="utf-8") as fh:
            after = json.load(fh)
        (ticket,) = after["tickets"].values()
        self.assertEqual(ticket["item"]["body"], "Original description")
        self.assertNotIn("resume-here", ticket["item"]["body"])
        self.assertEqual(after["counters"]["updates"], 0)
        self.assertEqual(after["counters"]["creates"], 1)
        with open(log_path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before_log)


class TestNoFieldsReplaced(Sandbox):
    """HH-T-006-2 / #50. HH-S-006: given a sync that changes nothing, when
    it runs, the report says 'no fields replaced'.
    Design: docs/harness-handoff/design/resume-here-sync.md."""

    def test_an_unchanged_sync_says_no_fields_replaced(self):
        self.wl("add", "Quiet ticket", "--priority", "P1")
        first = self.sync("--push-only")
        self.assertNotIn("no fields replaced", first)
        second = self.sync("--push-only")
        self.assertTrue(second.rstrip().endswith("no fields replaced"), second)
        self.assertNotIn("overwrote live ticket fields", second)

    def test_a_replaced_field_does_not_say_nothing_changed(self):
        item = self.wl("add", "Before", "--priority", "P1").strip()
        self.sync("--push-only")
        self.wl("update", item, "--title", "After")
        out = self.sync("--push-only")
        self.assertIn("overwrote live ticket fields", out)
        self.assertNotIn("no fields replaced", out)


class TestResumeBothSides(Sandbox):
    """HH-T-004-1 / #45. HH-S-004 first acceptance bullet: the section changed
    in the tracker and by the holding worker, so the sync shows a conflict
    with both texts, authors, and times, and the tracker text is unchanged.
    Design: docs/harness-handoff/design/resume-here-sync.md."""

    def test_both_sides_records_the_conflict_and_skips_the_push(self):
        item = self.wl(
            "add", "Resume the ticket", "--priority", "P1",
            "--body", "The description.").strip()
        self.wl(
            "checkpoint", item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "write the fold")
        self.sync("--push-only")
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        (key, ticket), = state["tickets"].items()
        remote_block = (
            "<!-- resume-here -->\n"
            "Resume here (Rick, 09:10)\n"
            "Next: hold until Rick decides\n"
            "<!-- /resume-here -->")
        ticket["item"]["body"] = "The description.\n\n" + remote_block
        with open(self.fake_state, "w", encoding="utf-8") as fh:
            json.dump(state, fh)
        self.wl(
            "checkpoint", item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "route review to the worker")
        rec = json.loads(self.wl("show", item))["checkpoint_history"][-1]
        out = self.sync("--push-only")
        self.assertIn("conflict: Resume here", out)
        self.assertIn("Rick", out)
        self.assertIn("09:10", out)
        self.assertIn(rec["recorded_by"], out)
        self.assertIn(rec["recorded_at"], out)
        self.assertIn("hold until Rick decides", out)
        self.assertIn("route review to the worker", out)
        self.assertIn("tracker text unchanged", out)
        with open(self.fake_state, encoding="utf-8") as fh:
            after = json.load(fh)
        body = after["tickets"][key]["item"]["body"]
        self.assertIn("hold until Rick decides", body)
        self.assertNotIn("route review to the worker", body)
        self.assertEqual(after["counters"]["updates"], 0)
        conflict = json.loads(self.wl("show", item))["_conflicts"][-1]
        self.assertEqual(conflict["field"], "resume_here")
        # #180: no editor reported, so the who line's name is unverified.
        self.assertEqual(conflict["remote_author"], "Rick (unverified)")
        self.assertEqual(conflict["remote_time"], "09:10")
        self.assertEqual(conflict["local_author"], rec["recorded_by"])
        self.assertEqual(conflict["local_time"], rec["recorded_at"])
        self.assertIn("hold until Rick decides", conflict["remote"])
        self.assertIn("route review to the worker", conflict["local"])


class TestResumeWorkerOnly(Sandbox):
    """HH-T-004-2 / #46. HH-S-004 second acceptance bullet: only the holding
    worker changed the section, so the sync shows no conflict and the tracker
    shows the worker's text.
    Design: docs/harness-handoff/design/resume-here-sync.md."""

    def test_a_worker_only_change_pushes_and_skips_the_conflict(self):
        item = self.wl(
            "add", "Resume the ticket", "--priority", "P1",
            "--body", "The description.").strip()
        self.wl(
            "checkpoint", item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "write the fold")
        self.sync("--push-only")
        with open(os.path.join(self.dir, ".work", "sync-state.json"),
                  encoding="utf-8") as fh:
            stored = json.load(fh)["items"][item].get("resume_here_hash")
        self.assertTrue(stored)
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        (key, ticket), = state["tickets"].items()
        self.assertIn("write the fold", ticket["item"]["body"])
        self.wl(
            "checkpoint", item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "route review to the worker")
        out = self.sync("--push-only")
        self.assertNotIn("conflict:", out)
        self.assertIn("conflicts=0", out)
        self.assertIn("updated=1", out)
        self.assertIn("route review to the worker", out)
        with open(self.fake_state, encoding="utf-8") as fh:
            after = json.load(fh)
        body = after["tickets"][key]["item"]["body"]
        self.assertIn("route review to the worker", body)
        self.assertNotIn("write the fold", body)
        self.assertEqual(after["counters"]["updates"], 1)
        shown = self.show(item)
        self.assertFalse(shown.get("_conflicts"))
        with open(os.path.join(self.dir, ".work", "sync-state.json"),
                  encoding="utf-8") as fh:
            later = json.load(fh)["items"][item].get("resume_here_hash")
        self.assertTrue(later)
        self.assertNotEqual(later, stored)


class TestTrackerNextAction(Sandbox):
    """HH-T-005-1 / #47. HH-S-005 first acceptance bullet: the next action was
    corrected in the tracker and no worker has changed it since the last
    sync, so the tracker still shows the correction and the resuming worker
    reads the correction.
    Design: docs/harness-handoff/design/resume-here-sync.md."""

    def _checkpoint(self, item, action):
        self.wl(
            "checkpoint", item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", action)

    def test_a_tracker_only_next_action_is_kept_and_read_back(self):
        item = self.wl(
            "add", "Resume the ticket", "--priority", "P1",
            "--body", "The description.").strip()
        self._checkpoint(item, "write the fold")
        self.sync("--push-only")
        first = self.show(item)
        original = first["checkpoint_history"][-1]
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        (key, ticket), = state["tickets"].items()
        body = ticket["item"]["body"]
        self.assertIn("Next: write the fold", body)
        ticket["item"]["body"] = body.replace(
            "Next: write the fold", "Next: hold until Rick decides", 1)
        with open(self.fake_state, "w", encoding="utf-8") as fh:
            json.dump(state, fh)
        log_path = os.path.join(self.dir, ".work", "todo.jsonl")
        with open(log_path, encoding="utf-8") as fh:
            before_log = fh.read()
        preview = self.sync("--push-only", "--dry-run")
        self.assertIn("would read the tracker's next action", preview)
        self.assertIn("hold until Rick decides", preview)
        self.assertIn("The tracker text is unchanged", preview)
        with open(log_path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before_log)
        shown = self.show(item)
        self.assertEqual(shown["checkpoint_history"], first["checkpoint_history"])
        self.assertIn("write the fold", shown["checkpoint_words"])
        out = self.sync("--push-only")
        self.assertIn("read the tracker's next action", out)
        self.assertNotIn("conflict:", out)
        self.assertIn("updated=0", out)
        with open(self.fake_state, encoding="utf-8") as fh:
            after = json.load(fh)
        remote = after["tickets"][key]["item"]["body"]
        self.assertIn("hold until Rick decides", remote)
        self.assertNotIn("write the fold", remote)
        self.assertEqual(after["counters"]["updates"], 0)
        kept = self.show(item)
        self.assertIn("Next action: hold until Rick decides.",
                      kept["checkpoint_words"])
        self.assertNotIn("write the fold", kept["checkpoint_words"])
        rec = kept["checkpoint_history"][-1]
        self.assertEqual(rec["next"]["text"], "hold until Rick decides")
        self.assertEqual(rec["recorded_by"], original["recorded_by"])
        self.assertEqual(rec["recorded_at"], original["recorded_at"])
        self.assertEqual(len(kept["checkpoint_history"]),
                         len(first["checkpoint_history"]) + 1)
        # #147: the record names who edited the tracker text, and the name
        # taken from the block is marked unverified.
        self.assertEqual(rec["next"]["edited_via"], "tracker")
        self.assertIn("unverified", rec["next"]["edited_by"])
        again = self.sync("--push-only")
        self.assertNotIn("read the tracker's next action", again)
        self.assertEqual(len(self.show(item)["checkpoint_history"]),
                         len(kept["checkpoint_history"]))


class TestMissingResumeConflict(Sandbox):
    """HH-T-005-2 / #48. HH-S-005 second acceptance bullet: the whole Resume
    here section is missing from the tracker, so the sync shows a conflict
    and does not restore the section.
    Design: docs/harness-handoff/design/resume-here-sync.md.
    The seven checks are the acceptance for this task."""

    def _checkpoint(self, item, action):
        self.wl(
            "checkpoint", item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", action)

    def _seed(self):
        item = self.wl(
            "add", "Resume the ticket", "--priority", "P1",
            "--body", "The description.").strip()
        self._checkpoint(item, "write the fold")
        self.sync("--push-only")
        return item

    def _stored_hash(self, item):
        path = os.path.join(self.dir, ".work", "sync-state.json")
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)["items"][item]["resume_here_hash"]

    def _rewrite_body(self, body):
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        (key, ticket), = state["tickets"].items()
        block = ""
        start = ticket["item"]["body"].find("<!-- resume-here -->")
        end = ticket["item"]["body"].find("<!-- /resume-here -->")
        if start >= 0 and end > start:
            block = ticket["item"]["body"][start:end + len("<!-- /resume-here -->")]
        rev = ticket["rev"]
        ticket["item"]["body"] = body
        with open(self.fake_state, "w", encoding="utf-8") as fh:
            json.dump(state, fh)
        return key, rev, block

    def _assert_gap_report(self, out, action):
        self.assertIn("conflict: Resume here", out)
        self.assertIn("The Resume here section is missing.", out)
        self.assertIn(action, out)
        self.assertIn("tracker text unchanged", out)
        self.assertIn("conflicts=1", out)
        self.assertIn("updated=0", out)

    def test_clean_item_whole_section_deleted(self):
        item = self._seed()
        before = self.show(item)
        stored = self._stored_hash(item)
        key, rev, block = self._rewrite_body("The description.")
        self.assertTrue(block)
        out = self.sync("--push-only")
        self._assert_gap_report(out, "write the fold")
        with open(self.fake_state, encoding="utf-8") as fh:
            after = json.load(fh)
        body = after["tickets"][key]["item"]["body"]
        self.assertEqual(body, "The description.")
        self.assertNotIn("<!-- resume-here -->", body)
        self.assertEqual(after["counters"]["updates"], 0)
        shown = self.show(item)
        self.assertEqual(shown["checkpoint_history"], before["checkpoint_history"])
        self.assertEqual(self._stored_hash(item), stored)
        conflicts = shown["_conflicts"]
        self.assertEqual(len(conflicts), 1)
        conflict = conflicts[0]
        original = before["checkpoint_history"][-1]
        self.assertEqual(conflict["field"], "resume_here")
        self.assertEqual(conflict["local"], block)
        self.assertEqual(conflict["remote"], "")
        self.assertEqual(conflict["local_author"], original["recorded_by"])
        self.assertEqual(conflict["local_time"], original["recorded_at"])
        self.assertEqual(conflict["remote_author"], "tracker")
        self.assertEqual(conflict["remote_time"], rev)

    def test_dirty_item_still_does_not_push(self):
        item = self._seed()
        key, rev, block = self._rewrite_body("The description.")
        self.wl("update", item, "--title", "Renamed during the gap")
        out = self.sync("--push-only")
        self._assert_gap_report(out, "write the fold")
        with open(self.fake_state, encoding="utf-8") as fh:
            after = json.load(fh)
        ticket = after["tickets"][key]
        self.assertEqual(ticket["item"]["body"], "The description.")
        self.assertNotIn("<!-- resume-here -->", ticket["item"]["body"])
        self.assertEqual(ticket["item"]["title"], "Resume the ticket")
        self.assertEqual(after["counters"]["updates"], 0)
        conflict = self.show(item)["_conflicts"][-1]
        self.assertEqual(conflict["local"], block)
        self.assertEqual(conflict["remote"], "")
        self.assertEqual(conflict["remote_time"], rev)

    def test_one_marker_left_is_the_same_conflict(self):
        item = self._seed()
        stored = self._stored_hash(item)
        before = self.show(item)["checkpoint_history"]
        key, _, _ = self._rewrite_body("The description.\n<!-- resume-here -->")
        out = self.sync("--push-only")
        self._assert_gap_report(out, "write the fold")
        with open(self.fake_state, encoding="utf-8") as fh:
            body = json.load(fh)["tickets"][key]["item"]["body"]
        self.assertEqual(body, "The description.\n<!-- resume-here -->")
        self.assertNotIn("<!-- /resume-here -->", body)
        self.assertEqual(self._stored_hash(item), stored)
        self.assertEqual(self.show(item)["checkpoint_history"], before)
        self.assertEqual(self.show(item)["_conflicts"][-1]["remote"], "")

    def test_missing_block_and_a_new_local_checkpoint(self):
        item = self._seed()
        key, _, _ = self._rewrite_body("The description.")
        self._checkpoint(item, "route review to the worker")
        out = self.sync("--push-only")
        self.assertIn("conflict: Resume here", out)
        self.assertIn("The Resume here section is missing.", out)
        self.assertIn("route review to the worker", out)
        self.assertIn("tracker text unchanged", out)
        with open(self.fake_state, encoding="utf-8") as fh:
            body = json.load(fh)["tickets"][key]["item"]["body"]
        self.assertEqual(body, "The description.")
        self.assertNotIn("<!-- resume-here -->", body)
        conflict = self.show(item)["_conflicts"][-1]
        self.assertEqual(conflict["remote"], "")
        self.assertIn("route review to the worker", conflict["local"])

    def test_dry_run_writes_nothing(self):
        item = self._seed()
        key, _, _ = self._rewrite_body("The description.")
        log_path = os.path.join(self.dir, ".work", "todo.jsonl")
        with open(log_path, encoding="utf-8") as fh:
            before_log = fh.read()
        out = self.sync("--push-only", "--dry-run")
        self.assertIn("conflict: Resume here", out)
        self.assertIn("The Resume here section is missing.", out)
        self.assertIn("write the fold", out)
        self.assertIn("tracker text unchanged", out)
        with open(log_path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before_log)
        with open(self.fake_state, encoding="utf-8") as fh:
            after = json.load(fh)
        self.assertEqual(after["tickets"][key]["item"]["body"], "The description.")
        self.assertEqual(after["counters"]["updates"], 0)
        self.assertFalse(self.show(item).get("_conflicts"))

    def test_a_later_sync_still_does_not_restore(self):
        item = self._seed()
        history = self.show(item)["checkpoint_history"]
        key, _, _ = self._rewrite_body("The description.")
        self.sync("--push-only")
        first = self.show(item)["_conflicts"]
        self.assertEqual(len(first), 1)
        again = self.sync("--push-only")
        self.assertIn("The Resume here section is missing.", again)
        with open(self.fake_state, encoding="utf-8") as fh:
            after = json.load(fh)
        body = after["tickets"][key]["item"]["body"]
        self.assertNotIn("<!-- resume-here -->", body)
        self.assertEqual(after["counters"]["updates"], 0)
        shown = self.show(item)
        self.assertEqual(shown["checkpoint_history"], history)
        self.assertGreaterEqual(len(shown["_conflicts"]), 1)
        self.assertEqual(shown["_conflicts"][0]["field"], "resume_here")
        self.assertEqual(shown["_conflicts"][0]["remote"], "")

    def test_no_stored_block_is_not_a_deletion(self):
        item = self.wl(
            "add", "Plain ticket", "--priority", "P1",
            "--body", "The description.").strip()
        first = self.sync("--push-only")
        self.assertNotIn("The Resume here section is missing.", first)
        self.assertFalse(self.show(item).get("_conflicts"))
        self._checkpoint(item, "write the fold")
        second = self.sync("--push-only")
        self.assertNotIn("The Resume here section is missing.", second)
        self.assertFalse(self.show(item).get("_conflicts"))
        with open(self.fake_state, encoding="utf-8") as fh:
            (ticket,) = json.load(fh)["tickets"].values()
        self.assertIn("<!-- resume-here -->", ticket["item"]["body"])
        self.assertIn("write the fold", ticket["item"]["body"])



class TestResumeResolve(Sandbox):
    """HH-S-026 / #29. The holding worker chooses the sponsor's Resume here
    text. That next action stands, the worker's block stays as a note with
    the worker's name, and both the resolve run and the next sync name who
    chose, the reason, the standing text, and the note. HH-T-026-2 / #90:
    a resolution with no reason is refused with 'give a reason' and leaves
    the conflict open.
    Design: docs/harness-handoff/design/resume-here-sync.md."""

    def _open_conflict(self):
        item = self.wl(
            "add", "Resume the ticket", "--priority", "P1",
            "--body", "The description.").strip()
        self.wl(
            "checkpoint", item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "write the fold")
        self.sync("--push-only")
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        (key, ticket), = state["tickets"].items()
        remote_block = (
            "<!-- resume-here -->\n"
            "Resume here (Rick, 09:10)\n"
            "Next: hold until Rick decides\n"
            "<!-- /resume-here -->")
        ticket["item"]["body"] = "The description.\n\n" + remote_block
        ticket["edited_by"] = "Rick"
        with open(self.fake_state, "w", encoding="utf-8") as fh:
            json.dump(state, fh)
        with open(os.path.join(self.dir, ".work", "config.yml"), "w",
                  encoding="utf-8") as fh:
            fh.write("handoff:\n  sponsors: [Rick]\n")
        self.wl(
            "checkpoint", item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "route review to the worker")
        self.sync("--push-only")
        return item, key

    def _rendered(self, item):
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        import checkpoint
        return checkpoint.resume_here(self.show(item))

    def test_sponsor_text_stands_and_the_report_names_who_chose(self):
        item, key = self._open_conflict()
        before = self.show(item)
        prev = before["checkpoint_history"][-1]
        conflict = before["_conflicts"][-1]
        worker = conflict["local_author"]
        with open(self.fake_state, encoding="utf-8") as fh:
            body_before = json.load(fh)["tickets"][key]["item"]["body"]
        counters_before = self.fake("_counters")
        resolved = self.wl(
            "--actor", "holding-worker",
            "resolve", item, "--field", "resume_here", "--take", "remote",
            "--reason", "Rick is deciding")
        self.assertIn(
            "Resume here resolved by holding-worker: Rick is deciding.",
            resolved)
        self.assertIn("hold until Rick decides stands.", resolved)
        self.assertIn("The other text is kept as a note.", resolved)
        self.assertNotIn("give a reason", resolved)
        self.assertEqual(self.fake("_counters"), counters_before)
        with open(self.fake_state, encoding="utf-8") as fh:
            self.assertEqual(
                json.load(fh)["tickets"][key]["item"]["body"], body_before)
        shown = self.show(item)
        self.assertFalse(shown.get("_conflicts"))
        note = shown["resume_here_notes"][-1]
        self.assertEqual(note["text"], conflict["local"])
        self.assertIn("route review to the worker", note["text"])
        self.assertEqual(note["by"], worker)
        self.assertEqual(shown["resume_here_resolution"]["by"], "holding-worker")
        self.assertEqual(shown["resume_here_resolution"]["why"], "Rick is deciding")
        self.assertEqual(
            shown["resume_here_resolution"]["text"], "hold until Rick decides")
        latest = shown["checkpoint_history"][-1]
        self.assertEqual(latest["next"]["text"], "hold until Rick decides")
        self.assertEqual(latest["recorded_by"], prev["recorded_by"])
        self.assertEqual(latest["recorded_at"], prev["recorded_at"])
        self.assertEqual(latest.get("baseline"), prev.get("baseline"))
        self.assertEqual(latest.get("revision"), prev.get("revision"))
        self.assertEqual(latest.get("evidence"), prev.get("evidence"))
        self.assertEqual(shown["checkpoint_history"][-2], prev)
        rendered = self._rendered(item)
        self.assertIn("hold until Rick decides", rendered)
        self.assertNotIn("route review to the worker", rendered)
        self.assertNotIn(note["text"], rendered)
        log_path = os.path.join(self.dir, ".work", "todo.jsonl")
        with open(log_path, encoding="utf-8") as fh:
            events = [json.loads(line) for line in fh if line.strip()]
        self.assertTrue(any(
            e.get("op") == "conflict"
            and (e.get("set") or {}).get("field") == "resume_here"
            for e in events))
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        import checkpoint
        with open(os.path.join(self.dir, ".work", "sync-state.json"),
                  encoding="utf-8") as fh:
            stored = json.load(fh)["items"][item]["resume_here_hash"]
        self.assertEqual(stored, checkpoint.block_hash(conflict["remote"]))
        out = self.sync("--push-only")
        self.assertIn(
            "Resume here resolved by holding-worker: Rick is deciding.", out)
        self.assertIn("hold until Rick decides stands.", out)
        self.assertIn("The other text is kept as a note.", out)
        self.assertNotIn("conflict: Resume here", out)
        self.assertIn("conflicts=0", out)
        with open(self.fake_state, encoding="utf-8") as fh:
            after = json.load(fh)
        body = after["tickets"][key]["item"]["body"]
        self.assertIn("hold until Rick decides", body)
        self.assertNotIn("route review to the worker", body)
        # #151: a later sync does not repeat a resolution already reported.
        again = self.sync("--push-only")
        self.assertNotIn("Resume here resolved by", again)

    def test_the_worker_cannot_override_the_sponsor(self):
        item, key = self._open_conflict()
        prev = self.show(item)["checkpoint_history"][-1]
        out = self.wl(
            "--actor", "holding-worker",
            "resolve", item, "--field", "resume_here", "--take", "local",
            "--reason", "the worker already has the review")
        self.assertIn("refused: a text the sponsor wrote stands", out)
        self.assertIn("hold until Rick decides stands.", out)
        self.assertIn("The other text is kept as a note.", out)
        shown = self.show(item)
        note = shown["resume_here_notes"][-1]
        self.assertIn("route review to the worker", note["text"])
        self.assertEqual(note["by"], prev["recorded_by"])
        latest = shown["checkpoint_history"][-1]
        self.assertEqual(latest["next"]["text"], "hold until Rick decides")
        self.assertNotEqual(latest["next"]["text"], "route review to the worker")
        self.assertEqual(latest["recorded_by"], prev["recorded_by"])
        self.assertEqual(latest["recorded_at"], prev["recorded_at"])
        nxt = self.sync("--push-only")
        self.assertIn("refused: a text the sponsor wrote stands", nxt)
        self.assertNotIn("conflict: Resume here", nxt)
        with open(self.fake_state, encoding="utf-8") as fh:
            after = json.load(fh)
        body = after["tickets"][key]["item"]["body"]
        self.assertIn("hold until Rick decides", body)
        self.assertNotIn("route review to the worker", body)

    def test_a_resolution_with_no_reason_is_refused(self):
        item, key = self._open_conflict()
        log_path = os.path.join(self.dir, ".work", "todo.jsonl")
        with open(log_path, encoding="utf-8") as fh:
            before = fh.read()
        shown = self.show(item)
        conflicts = shown["_conflicts"]
        history = shown["checkpoint_history"]
        with open(self.fake_state, encoding="utf-8") as fh:
            body_before = json.load(fh)["tickets"][key]["item"]["body"]
        counters_before = self.fake("_counters")
        reasons = [None, "", "   ", "\t\t", "\n"]
        for take in ("remote", "local"):
            for reason in reasons:
                args = [
                    "--actor", "holding-worker",
                    "resolve", item, "--field", "resume_here", "--take", take,
                ]
                if reason is not None:
                    args.extend(["--reason", reason])
                p = self.run_wl(*args)
                report = p.stdout + p.stderr
                self.assertNotEqual(p.returncode, 0, report)
                self.assertIn("give a reason", report)
                self.assertIn("The conflict is still open.", report)
                self.assertIn("Both texts remain.", report)
        with open(log_path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)
        after = self.show(item)
        self.assertEqual(after["_conflicts"], conflicts)
        self.assertEqual(after["checkpoint_history"], history)
        self.assertEqual(after["_conflicts"][-1]["local"], conflicts[-1]["local"])
        self.assertEqual(after["_conflicts"][-1]["remote"], conflicts[-1]["remote"])
        self.assertEqual(
            after["_conflicts"][-1]["local_author"], conflicts[-1]["local_author"])
        self.assertEqual(
            after["_conflicts"][-1]["remote_author"], conflicts[-1]["remote_author"])
        self.assertEqual(
            after["_conflicts"][-1]["local_time"], conflicts[-1]["local_time"])
        self.assertEqual(
            after["_conflicts"][-1]["remote_time"], conflicts[-1]["remote_time"])
        with open(self.fake_state, encoding="utf-8") as fh:
            self.assertEqual(
                json.load(fh)["tickets"][key]["item"]["body"], body_before)
        self.assertEqual(self.fake("_counters"), counters_before)
        kept = self.wl(
            "--actor", "holding-worker",
            "resolve", item, "--field", "resume_here", "--take", "remote",
            "--reason", "Rick is deciding")
        self.assertNotIn("give a reason", kept)

    def test_a_later_empty_reason_leaves_the_choice(self):
        item, key = self._open_conflict()
        self.wl(
            "--actor", "holding-worker",
            "resolve", item, "--field", "resume_here", "--take", "remote",
            "--reason", "Rick is deciding")
        chosen = self.show(item)
        notes = chosen["resume_here_notes"]
        history = chosen["checkpoint_history"]
        with open(os.path.join(self.dir, ".work", "sync-state.json"),
                  encoding="utf-8") as fh:
            stored = json.load(fh)["items"][item]["resume_here_hash"]
        log_path = os.path.join(self.dir, ".work", "todo.jsonl")
        with open(log_path, encoding="utf-8") as fh:
            before = fh.read()
        with open(self.fake_state, encoding="utf-8") as fh:
            body_before = json.load(fh)["tickets"][key]["item"]["body"]
        counters_before = self.fake("_counters")
        for reason in (None, "", "   ", "\t\t", "\n"):
            args = [
                "--actor", "holding-worker",
                "resolve", item, "--field", "resume_here", "--take", "remote",
            ]
            if reason is not None:
                args.extend(["--reason", reason])
            p = self.run_wl(*args)
            self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        with open(log_path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)
        after = self.show(item)
        self.assertEqual(after["resume_here_notes"], notes)
        self.assertEqual(after["checkpoint_history"], history)
        with open(os.path.join(self.dir, ".work", "sync-state.json"),
                  encoding="utf-8") as fh:
            self.assertEqual(
                json.load(fh)["items"][item]["resume_here_hash"], stored)
        with open(self.fake_state, encoding="utf-8") as fh:
            self.assertEqual(
                json.load(fh)["tickets"][key]["item"]["body"], body_before)
        self.assertEqual(self.fake("_counters"), counters_before)

    def test_a_title_conflict_still_resolves_without_a_reason(self):
        item = self.wl("add", "Contested title", "--priority", "P1").strip()
        self.wl(
            "conflict", item, "--field", "title",
            "--local", "Contested title", "--remote", "Renamed title",
            "--remote-rev", "2026-01-01T00:00:00Z")
        out = self.wl("resolve", item, "--field", "title", "--take", "remote")
        self.assertNotIn("give a reason", out)
        self.assertIn("Contested title -> Renamed title", out)
        shown = self.show(item)
        self.assertEqual(shown["title"], "Renamed title")
        self.assertNotIn("_conflicts", shown)


class TestUnreachableLeavesCheckpoint(Sandbox):
    """HH-T-003-2 / #44. HH-S-003: given the tracker cannot be reached, when
    the holding worker syncs, the report says the ticket was not updated and
    the checkpoint the holding worker recorded is unchanged.
    Design: docs/harness-handoff/design/resume-here-sync.md."""

    def test_a_push_that_cannot_reach_leaves_the_checkpoint(self):
        item = self.wl("add", "Resume the ticket", "--priority", "P1").strip()
        self.wl(
            "checkpoint", item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", "write the fold")
        log_path = os.path.join(self.dir, ".work", "todo.jsonl")
        with open(log_path, encoding="utf-8") as fh:
            before = fh.read()
        history = json.loads(self.wl("show", item))["checkpoint_history"]
        wrapper = os.path.join(self.dir, "unreachable-adapter")
        with open(wrapper, "w", encoding="utf-8") as fh:
            fh.write(
                "#!/usr/bin/env python3\n"
                "import os, sys\n"
                "fake = os.environ['WORKLOG_REAL_ADAPTER']\n"
                "if len(sys.argv) > 1 and sys.argv[1] == 'push':\n"
                "    sys.stderr.write('unreachable\\n')\n"
                "    sys.exit(4)\n"
                "os.execv(sys.executable, [sys.executable, fake, *sys.argv[1:]])\n")
        os.chmod(wrapper, 0o755)
        env = dict(self.env,
                   WORKLOG_TICKET_ADAPTER=wrapper,
                   WORKLOG_REAL_ADAPTER=self.adapter)
        p = self.run_wl("sync", "--push-only", "--retry-base-delay", "0",
                        env=env)
        text = p.stdout + p.stderr
        self.assertEqual(p.returncode, 0, text)
        self.assertIn("The ticket was not updated", text)
        self.assertIn("the local checkpoint is unchanged", text)
        with open(log_path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)
        after = json.loads(self.wl("show", item))
        self.assertEqual(after["checkpoint_history"], history)
        self.assertEqual(self.fake("_count"), "0")


HOLDER = "sam"
REASON = "the sponsor wrote the next action"


class ResumeConflictHelpers:
    """Build and resolve a Resume here conflict against the fake tracker.
    Mixed into a Sandbox test case; shared with test_rel001_exit (#213)."""

    def _checkpoint(self, item, action, actor=None):
        args = [
            "checkpoint", item,
            "--url", URL, "--sha", SHA,
            "--baseline-revision", SHA, "--baseline-command", "pytest -q",
            "--baseline-result", "green",
            "--next-action", action,
        ]
        if actor:
            args = ["--actor", actor, *args]
        self.wl(*args)

    def _block(self, next_line, who="Rick", when="09:10"):
        return (
            "<!-- resume-here -->\n"
            "Resume here (%s, %s)\n"
            "%s\n"
            "<!-- /resume-here -->" % (who, when, next_line))

    def _both_sides(self, remote_next="Next: hold until Rick decides",
                    local_action="route review to the worker",
                    owner=HOLDER, editor="Rick", sponsors="[Rick]",
                    who="Rick"):
        if sponsors is not None:
            with open(os.path.join(self.dir, ".work", "config.yml"), "w",
                      encoding="utf-8") as fh:
                fh.write("handoff:\n  sponsors: %s\n" % sponsors)
        item = self.wl(
            "add", "Resume the ticket", "--priority", "P1",
            "--body", "The description.").strip()
        self._checkpoint(item, "write the fold")
        self.sync("--push-only")
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        (key, ticket), = state["tickets"].items()
        remote = self._block(remote_next, who=who)
        ticket["item"]["body"] = "The description.\n\n" + remote
        if editor:
            # US-041 / #180: the tracker account that last edited the body.
            ticket["edited_by"] = editor
        with open(self.fake_state, "w", encoding="utf-8") as fh:
            json.dump(state, fh)
        self.wl("update", item, "--owner", owner)
        self._checkpoint(item, local_action, actor=owner)
        out = self.sync("--push-only")
        self.assertIn("conflict: Resume here", out)
        self.assertEqual(self._updates(), 0)
        return item, key, remote

    def _missing(self, owner=HOLDER):
        item = self.wl(
            "add", "Resume the ticket", "--priority", "P1",
            "--body", "The description.").strip()
        self._checkpoint(item, "write the fold", actor=owner)
        self.wl("update", item, "--owner", owner)
        self.sync("--push-only")
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        (key, ticket), = state["tickets"].items()
        ticket["item"]["body"] = "The description."
        with open(self.fake_state, "w", encoding="utf-8") as fh:
            json.dump(state, fh)
        out = self.sync("--push-only")
        self.assertIn("conflict: Resume here", out)
        self.assertIn("The Resume here section is missing.", out)
        self.assertEqual(self._updates(), 0)
        return item, key

    def _updates(self):
        with open(self.fake_state, encoding="utf-8") as fh:
            return json.load(fh)["counters"]["updates"]

    def _body(self, key):
        with open(self.fake_state, encoding="utf-8") as fh:
            return json.load(fh)["tickets"][key]["item"]["body"]

    def _stored_hash(self, item):
        path = os.path.join(self.dir, ".work", "sync-state.json")
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)["items"][item]["resume_here_hash"]

    def _render(self, item):
        script = (
            "import sys\n"
            "sys.path.insert(0, 'bin/wiki-ticket')\n"
            "import checkpoint\n"
            "from fold import fold\n"
            "item = fold(('.work/todo.jsonl', '.work/done.jsonl')).items[sys.argv[1]]\n"
            "sys.stdout.write(checkpoint.resume_here(item) or '')\n"
        )
        p = subprocess.run(
            [sys.executable, "-c", script, item],
            cwd=self.dir, capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout

    def _log_text(self):
        with open(os.path.join(self.dir, ".work", "todo.jsonl"),
                  encoding="utf-8") as fh:
            return fh.read()

    def _resolve(self, item, take, reason=REASON):
        return self.wl(
            "--actor", HOLDER,
            "resolve", item, "--field", "resume_here", "--take", take,
            "--reason", reason)


class TestResolveResumeConflict(ResumeConflictHelpers, Sandbox):
    """HH-T-026-1 / #89. HH-S-026 first acceptance bullet: resolving a
    Resume here conflict keeps both texts. The sponsor's text stands, the
    worker's text is a note, and the report names who chose and why.
    Design: docs/harness-handoff/design/resume-here-sync.md.
    The six checks are the acceptance for this task. An empty reason is
    issue 90 and is not covered here."""

    def test_sponsor_text_stands_and_the_worker_text_is_a_note(self):
        item, key, remote = self._both_sides()
        before = self.show(item)
        before_rec = before["checkpoint_history"][-1]
        conflict = before["_conflicts"][-1]
        out = self._resolve(item, "remote")
        self.assertIn(HOLDER, out)
        self.assertIn(REASON, out)
        self.assertIn("The other text is kept as a note.", out)
        self.assertEqual(self._updates(), 0)
        shown = self.show(item)
        rec = shown["checkpoint_history"][-1]
        self.assertEqual(rec["next"]["text"], "hold until Rick decides")
        self.assertNotEqual(rec["next"]["text"], "route review to the worker")
        self.assertEqual(rec["recorded_by"], before_rec["recorded_by"])
        self.assertEqual(rec["recorded_at"], before_rec["recorded_at"])
        self.assertEqual(rec["baseline"], before_rec["baseline"])
        self.assertEqual(rec["revision"], before_rec["revision"])
        self.assertEqual(rec.get("evidence"), before_rec.get("evidence"))
        note = shown["resume_here_notes"][-1]
        self.assertEqual(note["by"], conflict["local_author"])
        self.assertEqual(note["by"], before_rec["recorded_by"])
        self.assertIn("route review to the worker", note["text"])
        rendered = self._render(item)
        self.assertIn("hold until Rick decides", rendered)
        self.assertNotIn("route review to the worker", rendered)
        self.assertNotIn(note["text"], rendered)
        self.assertNotIn("_conflicts", shown)
        self.assertTrue(any(e.get("op") == "conflict" for e in self.log_events()))
        self.assertEqual(
            self._stored_hash(item),
            hashlib.sha256(remote.encode("utf-8")).hexdigest())
        self.assertIn("hold until Rick decides", self._body(key))
        nxt = self.sync("--push-only")
        self.assertIn(HOLDER, nxt)
        self.assertIn(REASON, nxt)
        self.assertIn("The other text is kept as a note.", nxt)
        self.assertNotIn("conflict: Resume here", nxt)
        body = self._body(key)
        self.assertIn("hold until Rick decides", body)
        self.assertNotIn("route review to the worker", body)

    def test_worker_cannot_override_the_sponsor(self):
        item, key, remote = self._both_sides()
        out = self._resolve(item, "local")
        self.assertIn("refused: a text the sponsor wrote stands", out)
        self.assertIn(HOLDER, out)
        self.assertIn(REASON, out)
        self.assertIn("The other text is kept as a note.", out)
        shown = self.show(item)
        rec = shown["checkpoint_history"][-1]
        self.assertEqual(rec["next"]["text"], "hold until Rick decides")
        self.assertNotEqual(rec["next"]["text"], "route review to the worker")
        note = shown["resume_here_notes"][-1]
        self.assertIn("route review to the worker", note["text"])
        self.assertEqual(note["by"], HOLDER)
        rendered = self._render(item)
        self.assertIn("hold until Rick decides", rendered)
        self.assertNotIn("route review to the worker", rendered)
        self.assertEqual(self._updates(), 0)
        self.assertEqual(
            self._stored_hash(item),
            hashlib.sha256(remote.encode("utf-8")).hexdigest())
        nxt = self.sync("--push-only")
        self.assertIn("refused: a text the sponsor wrote stands", nxt)
        self.assertIn("The other text is kept as a note.", nxt)
        self.assertNotIn("conflict: Resume here", nxt)
        self.assertIn("hold until Rick decides", self._body(key))
        self.assertNotIn("route review to the worker", self._body(key))

    def test_a_resolution_that_drops_a_text_is_refused(self):
        item, key, _remote = self._both_sides()
        before_log = self._log_text()
        before = self.show(item)
        before_body = self._body(key)
        for take in ("remote", "local"):
            p = self.run_wl(
                "--actor", HOLDER,
                "resolve", item, "--field", "resume_here", "--take", take)
            self.assertNotEqual(p.returncode, 0, take)
            self.assertIn("keep the other text as a note", p.stderr)
            self.assertEqual(self._log_text(), before_log)
            shown = self.show(item)
            self.assertEqual(shown["checkpoint_history"], before["checkpoint_history"])
            self.assertEqual(shown["_conflicts"], before["_conflicts"])
            self.assertEqual(self._body(key), before_body)
            self.assertEqual(self._updates(), 0)
            self.assertIn("hold until Rick decides", shown["_conflicts"][-1]["remote"])
            self.assertIn("route review to the worker", shown["_conflicts"][-1]["local"])

    def test_missing_block_keeps_the_worker_section(self):
        item, key = self._missing()
        before = self.show(item)
        conflict = before["_conflicts"][-1]
        before_rec = before["checkpoint_history"][-1]
        out = self._resolve(item, "local", reason="the tracker lost the section")
        self.assertIn("The other text is kept as a note.", out)
        self.assertIn("the tracker lost the section", out)
        self.assertEqual(self._updates(), 0)
        shown = self.show(item)
        rec = shown["checkpoint_history"][-1]
        self.assertEqual(rec["next"]["text"], "write the fold")
        self.assertEqual(rec["recorded_by"], before_rec["recorded_by"])
        self.assertEqual(rec["recorded_at"], before_rec["recorded_at"])
        self.assertEqual(rec["baseline"], before_rec["baseline"])
        self.assertEqual(rec["revision"], before_rec["revision"])
        note = shown["resume_here_notes"][-1]
        self.assertEqual(note["by"], "tracker")
        self.assertEqual(note["text"], "")
        self.assertNotIn("_conflicts", shown)
        self.assertEqual(
            self._stored_hash(item),
            hashlib.sha256(conflict["local"].encode("utf-8")).hexdigest())
        nxt = self.sync("--push-only")
        self.assertNotIn("conflict: Resume here", nxt)
        self.assertIn("The other text is kept as a note.", nxt)
        body = self._body(key)
        self.assertIn("<!-- resume-here -->", body)
        self.assertIn("write the fold", body)
        self.assertEqual(self._updates(), 1)

    def test_choosing_the_empty_side_keeps_the_worker_block_as_a_note(self):
        item, key = self._missing()
        conflict = self.show(item)["_conflicts"][-1]
        out = self._resolve(item, "remote", reason="the tracker side was empty")
        self.assertIn("The other text is kept as a note.", out)
        self.assertEqual(self._updates(), 0)
        shown = self.show(item)
        note = shown["resume_here_notes"][-1]
        self.assertEqual(note["text"], conflict["local"])
        self.assertEqual(note["by"], conflict["local_author"])
        self.assertIn("write the fold", note["text"])
        rendered = self._render(item)
        self.assertNotIn("write the fold", rendered)
        self.assertNotIn(note["text"], rendered)
        self.assertNotIn("_conflicts", shown)
        self.assertTrue(any(e.get("op") == "conflict" for e in self.log_events()))
        nxt = self.sync("--push-only")
        self.assertNotIn("conflict: Resume here", nxt)
        after = self.show(item)
        self.assertEqual(after["resume_here_notes"][-1]["text"], conflict["local"])
        self.assertEqual(after["resume_here_notes"][-1]["by"], conflict["local_author"])
        self.assertNotIn("write the fold", self._body(key))

    def test_someone_who_does_not_hold_the_claim_is_refused(self):
        item, _key, _remote = self._both_sides()
        self.wl("update", item, "--owner", "bea")
        before_log = self._log_text()
        before = self.show(item)
        p = self.run_wl(
            "--actor", HOLDER,
            "resolve", item, "--field", "resume_here", "--take", "remote",
            "--reason", REASON)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("claim held by bea", p.stderr)
        self.assertEqual(self._log_text(), before_log)
        shown = self.show(item)
        self.assertEqual(shown["_conflicts"], before["_conflicts"])
        self.assertEqual(shown["checkpoint_history"], before["checkpoint_history"])
        self.assertIn("hold until Rick decides", shown["_conflicts"][-1]["remote"])
        self.assertIn("route review to the worker", shown["_conflicts"][-1]["local"])

    def test_a_blocker_without_a_link_is_refused(self):
        item, _key, _remote = self._both_sides(
            remote_next="Next: BLOCKED waiting on the board")
        before_log = self._log_text()
        before = self.show(item)
        p = self.run_wl(
            "--actor", HOLDER,
            "resolve", item, "--field", "resume_here", "--take", "remote",
            "--reason", REASON)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("link the authoritative record", p.stderr)
        self.assertEqual(self._log_text(), before_log)
        shown = self.show(item)
        self.assertEqual(shown["_conflicts"], before["_conflicts"])
        self.assertEqual(shown["checkpoint_history"], before["checkpoint_history"])
        self.assertIn("BLOCKED waiting on the board", shown["_conflicts"][-1]["remote"])
        self.assertIn("route review to the worker", shown["_conflicts"][-1]["local"])

    def test_a_linked_blocker_stands(self):
        link = "https://github.com/SpillwaveSolutions/planning-board/issues/430"
        item, key, remote = self._both_sides(
            remote_next="Next: BLOCKED waiting on the board (%s)" % link)
        before = self.show(item)
        before_rec = before["checkpoint_history"][-1]
        out = self._resolve(item, "remote")
        self.assertIn("The other text is kept as a note.", out)
        shown = self.show(item)
        rec = shown["checkpoint_history"][-1]
        self.assertEqual(rec["next"]["type"], "blocker")
        self.assertEqual(rec["next"]["text"], "waiting on the board")
        self.assertEqual(rec["next"]["link"], link)
        self.assertEqual(rec["next"]["cleared_by"], "Rick")
        self.assertEqual(rec["recorded_by"], before_rec["recorded_by"])
        self.assertEqual(rec["recorded_at"], before_rec["recorded_at"])
        note = shown["resume_here_notes"][-1]
        self.assertIn("route review to the worker", note["text"])
        self.assertEqual(note["by"], before_rec["recorded_by"])
        rendered = self._render(item)
        self.assertIn("BLOCKED", rendered)
        self.assertIn(link, rendered)
        self.assertNotIn("route review to the worker", rendered)
        self.assertNotIn(note["text"], rendered)
        self.assertNotIn("_conflicts", shown)
        self.assertEqual(self._updates(), 0)
        self.assertEqual(
            self._stored_hash(item),
            hashlib.sha256(remote.encode("utf-8")).hexdigest())
        nxt = self.sync("--push-only")
        self.assertNotIn("conflict: Resume here", nxt)
        self.assertIn(link, self._body(key))
        self.assertNotIn("route review to the worker", self._body(key))

    # #181: only a configured sponsor's tracker-verified text stands.

    def test_a_non_sponsor_editor_lets_the_worker_keep_its_text(self):
        item, key, remote = self._both_sides(editor="bea")
        conflict = self.show(item)["_conflicts"][-1]
        self.assertEqual(conflict["remote_author"], "bea")
        out = self._resolve(item, "local", reason="bea is not the sponsor")
        self.assertNotIn("refused", out)
        self.assertIn("edited by bea, who is not a configured sponsor", out)
        self.assertIn("route review to the worker stands.", out)
        self.assertIn("The other text is kept as a note.", out)
        shown = self.show(item)
        rec = shown["checkpoint_history"][-1]
        self.assertEqual(rec["next"]["text"], "route review to the worker")
        note = shown["resume_here_notes"][-1]
        self.assertIn("hold until Rick decides", note["text"])
        self.assertEqual(note["by"], "bea")
        self.assertNotIn("refused", shown["resume_here_resolution"])

    def test_a_non_sponsor_editor_may_also_be_chosen(self):
        item, _key, _remote = self._both_sides(editor="bea")
        out = self._resolve(item, "remote", reason="bea is right")
        self.assertNotIn("refused", out)
        rec = self.show(item)["checkpoint_history"][-1]
        self.assertEqual(rec["next"]["text"], "hold until Rick decides")

    def test_an_unverified_sponsor_name_is_not_the_sponsor(self):
        # No editor reported: the who line says Rick, a sponsor, but it is
        # text anyone can type, so the worker may keep its own text.
        item, _key, _remote = self._both_sides(editor="")
        conflict = self.show(item)["_conflicts"][-1]
        self.assertEqual(conflict["remote_author"], "Rick (unverified)")
        out = self._resolve(item, "local", reason="unverified")
        self.assertNotIn("refused", out)
        self.assertIn("names Rick, a sponsor, but the tracker did not "
                      "report that editor", out)
        rec = self.show(item)["checkpoint_history"][-1]
        self.assertEqual(rec["next"]["text"], "route review to the worker")

    def test_only_a_tracker_reported_editor_is_marked_verified(self):
        # Council F3: the conflict records whether the tracker reported it.
        item, _key, _remote = self._both_sides(editor="Rick")
        self.assertIs(self.show(item)["_conflicts"][-1].get(
            "remote_verified"), True)

    def test_an_unflagged_conflict_is_not_the_sponsors_text(self):
        # Council F3: a conflict recorded before remote_verified existed
        # carries a plain who-line name. It must not count as the sponsor's.
        item, _key, _remote = self._both_sides(editor="Rick")
        log = os.path.join(self.dir, ".work", "todo.jsonl")
        with open(log, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        out_lines = []
        for line in lines:
            ev = json.loads(line)
            if ev.get("op") == "conflict":
                ev["set"].pop("remote_verified", None)
            out_lines.append(json.dumps(ev, sort_keys=True))
        with open(log, "w", encoding="utf-8") as fh:
            fh.write("\n".join(out_lines) + "\n")
        out = self._resolve(item, "local", reason="old conflict")
        self.assertNotIn("refused", out)
        rec = self.show(item)["checkpoint_history"][-1]
        self.assertEqual(rec["next"]["text"], "route review to the worker")

    def test_a_forged_who_line_does_not_make_the_sponsor(self):
        # bea edited the tracker and typed Rick into the who line.
        item, _key, _remote = self._both_sides(editor="bea", who="Rick")
        conflict = self.show(item)["_conflicts"][-1]
        self.assertEqual(conflict["remote_author"], "bea")
        out = self._resolve(item, "local", reason="forged")
        self.assertNotIn("refused", out)
        rec = self.show(item)["checkpoint_history"][-1]
        self.assertEqual(rec["next"]["text"], "route review to the worker")

    def test_a_sponsor_alias_in_any_case_stands(self):
        item, _key, _remote = self._both_sides(
            editor="richardhightower", sponsors="[RichardHightower, rick]")
        out = self._resolve(item, "local", reason="try to override")
        self.assertIn("refused: a text the sponsor wrote stands", out)
        self.assertIn("richardhightower is a configured sponsor", out)
        rec = self.show(item)["checkpoint_history"][-1]
        self.assertEqual(rec["next"]["text"], "hold until Rick decides")

    def test_with_no_sponsors_configured_nobody_is_the_sponsor(self):
        item, _key, _remote = self._both_sides(sponsors=None)
        out = self._resolve(item, "local", reason="no sponsor configured")
        self.assertNotIn("refused", out)
        self.assertIn("edited by Rick, who is not a configured sponsor", out)
        rec = self.show(item)["checkpoint_history"][-1]
        self.assertEqual(rec["next"]["text"], "route review to the worker")


class TestTrackerAuthor(Sandbox):
    """#180. The tracker side of a Resume here conflict names the editor
    the tracker reports, not the block's own who line."""

    def _conflict(self, editor):
        item = self.wl(
            "add", "Resume the ticket", "--priority", "P1",
            "--body", "The description.").strip()
        args = ["--url", URL, "--sha", SHA, "--baseline-revision", SHA,
                "--baseline-command", "pytest -q", "--baseline-result",
                "green"]
        self.wl("checkpoint", item, *args, "--next-action", "write the fold")
        self.sync("--push-only")
        with open(self.fake_state, encoding="utf-8") as fh:
            state = json.load(fh)
        (_key, ticket), = state["tickets"].items()
        ticket["item"]["body"] = (
            "The description.\n\n<!-- resume-here -->\n"
            "Resume here (Rick, 09:10)\n"
            "Next: hold until Rick decides\n<!-- /resume-here -->")
        if editor:
            ticket["edited_by"] = editor
        with open(self.fake_state, "w", encoding="utf-8") as fh:
            json.dump(state, fh)
        self.wl("checkpoint", item, *args,
                "--next-action", "route review to the worker")
        out = self.sync("--push-only")
        self.assertIn("conflict: Resume here", out)
        return out, json.loads(self.wl("show", item))["_conflicts"][-1]

    def test_a_forged_who_line_does_not_change_the_author(self):
        out, conflict = self._conflict("bea")
        self.assertEqual(conflict["remote_author"], "bea")
        self.assertEqual(conflict["remote_time"], "09:10")
        self.assertIn("  tracker bea 09:10", out)
        self.assertNotIn("  tracker Rick", out)

    def test_no_reported_editor_marks_the_name_unverified(self):
        out, conflict = self._conflict("")
        self.assertEqual(conflict["remote_author"], "Rick (unverified)")
        self.assertIn("  tracker Rick (unverified) 09:10", out)


class TestTrackerEditorHelper(unittest.TestCase):
    """#180. The fallback order: reported editor, unverified who, tracker."""

    def test_order(self):
        sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
        import sync_dispatch
        block = "Resume here (Rick, 09:10)\nNext: x"
        self.assertEqual(
            sync_dispatch.tracker_editor({"edited_by": " bea "}, block), "bea")
        self.assertEqual(
            sync_dispatch.tracker_editor({}, block), "Rick (unverified)")
        self.assertEqual(sync_dispatch.tracker_editor(None, ""), "tracker")


if __name__ == "__main__":
    unittest.main(verbosity=2)
