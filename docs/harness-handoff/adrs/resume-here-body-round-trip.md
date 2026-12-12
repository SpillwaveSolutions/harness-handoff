---
cursor:
  subagentId: "bc-5b1c127a-9ffb-513e-8b6c-17b9d9a65180"
id: HH-002
slug: resume-here-body-round-trip
title: Read the Resume here section back before a sync overwrites it
date: 2026-12-12
status: proposed
deciders: [Richard Hightower]
requirements: [FR-005, FR-026, Q-003]
related: [FR-004, FR-006, FR-007, P-003, A-002, OUT-004]
supersedes: null
code:
  repo: SpillwaveSolutions/wiki_ticket_sdd
  commit: 3898aa810e225349667c0e88373d6378d1d4e5c0
---

# Read the Resume here section back before a sync overwrites it

**Status: proposed.** Q-003 is unanswered. Richard Hightower decides by 2027-01-15. This ADR recommends option A and does not adopt it.

Q-003 asks who owns the ticket text in the tracker. The two options are below. The question itself marks the first as recommended. FR-004, FR-005, and FR-026 are written for that option. They cannot be met by the second.

## Context

A person who edits a ticket in the tracker loses that edit at the next sync, and the report does not say the body was replaced (P-003). Issue 430 wants a Resume here section in the ticket text, so the sponsor can steer from the tracker. Under today's push, that section would be rebuilt from the log.

Sync runs observe, then push, then pull (`sync`, lines 1422–1439).

- Observe classifies orphans and remote closes. Its docstring says title and body are not ingested.
- A push of a dirty item sends a body built entirely from the local item: the marker, the local body, and the worklog id line. The GitHub adapter's update always passes that string as `--body`.
- Pull can ingest a body, because `body` is an ingest field. It runs after the push. If the push already rewrote the ticket, pull sees an echo of itself and skips it (`canonical_hash` against `last_pushed_hash`).
- Before a dirty push, the dispatcher does read the live ticket (`snapshot_remote`). The overwrite report then diffs title, status, priority, milestone, and assignee. Body is left out on purpose, so a long description does not bury the line that matters.

So a tracker-only edit can survive one sync when the local item is clean: the push is skipped, and pull ingests the body. The edit dies as soon as a worker syncs a real change. The checkpoint update is exactly that change. Push-only never pulls, and the GitHub integration note says a push overwrites the body from the log.

There is no Resume here section in the code. The body is one string.

Release 1 requires three outcomes.

- FR-005. A correction made only in the tracker is still there after the next sync, and the resuming worker reads it. If the whole section is missing, the sync shows a conflict and does not put the section back quietly.
- FR-004. If the tracker and a worker both changed the section since the last sync, the worker sees both texts, both authors, and both times, and the tracker text is left as it is.
- FR-026. The holding worker ends that conflict by choosing which text stands, keeping the other as a note, and giving a reason. A choice with no reason is refused.

FR-006 asks the dry run to name the ticket text, including the Resume here section, with the old and new value, and to change nothing. FR-007 says the resuming worker then sees the corrected text.

OUT-004 and A-002 limit the round trip to GitHub Issues until Q-011 says Jira, Azure DevOps, or Linear can do it. PRs #456, #457, and #458 did not change the push or the body builder.

## Options

### Option A — read the section back and check it

Before any push writes a ticket body, read the live body and take the Resume here section out of it. Compare that section with the section last synced.

- Only the tracker changed. Ingest the correction into the shared record. Do not push the local text over it. The next worker reads the correction (FR-005, FR-007).
- Both sides changed. Do not push. Report both texts, who wrote each, and when. Leave the tracker text unchanged (FR-004).
- The section is missing. Report a conflict. Do not restore it as a side effect of the push (FR-005).
- Only the worker changed it, or nobody did. Push as today. No conflict (FR-004).

The holding worker resolves a conflict by naming which text stands, keeping the other as a note, and giving a reason. The sync report records who chose and why. No reason, no resolution (FR-026).

The dry run reports the Resume here section by itself, old value and new value, and writes nothing (FR-006). It does not dump the rest of the body. That keeps the reason body was left out of `OVERWRITE_FIELDS`.

The read is the snapshot the dispatcher already takes, extended to tickets that are not dirty and to push-only runs, and it happens before the push rather than after. GitHub Issues only, until Q-011.

### Option B — stay push-only and refuse tracker edits

The log remains the only writer of the body. The product does not ingest a tracker edit of the section. A detected edit is reported as refused, and the push restores the log text. People steer by `worklog update`, then sync, which is what `docs/integrations/fallback-github.md` already tells them.

This is an explicit refusal, not today's silent overwrite. It still does not keep the correction, so FR-005 fails, and FR-004's "both texts, tracker unchanged" does not happen. FR-026 has nothing to resolve.

## Decision

Recommend option A. Do not adopt it until Q-003 is answered.

Option A is the recommendation because the Resume here section is how a person steers a handoff, FR-005 is a release 1 must, and the cost of staying silent is the sponsor's correction disappearing under the next worker's sync. Option B is the smaller change and matches the current integration note. It is the wrong default for a section whose purpose is to be corrected in the tracker.

If Rick chooses option B, FR-004, FR-005, and FR-026 have to be rewritten before release 1, and this ADR is superseded by that record. Until then, implementation waits.

## Consequences

If option A is accepted:

- A sync that would overwrite a tracker correction either ingests it or stops with both texts on the report. The GitHub issue body is not rewritten in the conflict case.
- `worklog resolve --take local|remote` is not enough for FR-026. It writes an update, asks for no reason, and drops the other value. Resolution has to store the losing text as a note and refuse an empty reason.
- Push-only must perform this read. Today push-only observes, and observe does not ingest title or body.
- The whole-body ingest on pull stays for the rest of the description. Only the Resume here section gets the conflict rule. Mixing the two without a marked section would treat a prose edit and a checkpoint edit as the same string.
- Trackers other than GitHub Issues stay out of scope (OUT-004). If A-002 is false, FR-005 holds for GitHub Issues only.
- The pre-push snapshot already exists for dirty tickets. The new work is to parse one section, to read when the item is not dirty, and to skip the body write when the section disagrees. It is not a second sync path. Spec §9 still says remote changes enter the same log.

If option B is accepted:

- The silent body overwrite becomes a reported refusal, and the integration note stays true.
- Release 1 cannot claim that a tracker correction survives.
- No note, no reason, and no conflict UI for this section.

## Code this is grounded in

Read at `3898aa810e225349667c0e88373d6378d1d4e5c0` on `main`. `plugin/scripts/sync_dispatch.py` matches `bin/wiki-ticket/sync_dispatch.py`.

- `bin/wiki-ticket/sync_dispatch.py` lines 28–29. `INGEST_FIELDS` includes `body`, so pull is willing to ingest it.
- Lines 557–560. `OVERWRITE_FIELDS` is title, status, priority, milestone, assignee. The comment says body is omitted because it is long enough to hide the useful line.
- Lines 583–631. `snapshot_remote` stores the live ticket before the push. `note_overwrite` diffs only `OVERWRITE_FIELDS`, so a body that was fetched is never reported.
- Lines 1225–1231. `observe_remote`: "This is not full pull-sync — title/body are not ingested."
- Lines 1422–1439. Observe, then push, then pull.
- Lines 907–919. Pull skips a line whose hash matches the last push, which is the echo of a body just overwritten.
- `adapters/github/adapter` `build_body` (lines 187–195) joins the marker, `item["body"]`, and the worklog id. `cmd_push` (lines 272–279) sends that string on every update. `readable_body` (lines 198–206) and `to_line` (lines 209–219) strip the marker on the way back, so a round trip of the readable text is possible. Nothing in that path knows a section called Resume here.
- `docs/integrations/fallback-github.md` (lines 71–77). The durable body edit is `worklog update --body`, then sync. Push-only overwrites the GitHub body from the log.
- `bin/wiki-ticket/worklog` `cmd_resolve` (lines 496–509). Takes local or remote, records no reason, keeps no losing text.

The PRD's citations (`observe_remote` about line 1231, `build_body` about line 187, `OVERWRITE_FIELDS` about line 559) match this commit. Those files are unchanged since `daa9a04`.
