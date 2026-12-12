---
cursor:
  subagentId: "bc-5b1c127a-9ffb-513e-8b6c-17b9d9a65180"
id: HH-003
slug: idempotent-ticket-create
title: Idempotent ticket create, with duplicates reported and collapsed
date: 2026-12-12
status: proposed
deciders: [Richard Hightower]
requirements: [FR-018, TR-011]
related: [P-004, R-003, Q-009, Q-016, TR-009]
supersedes: null
code:
  repo: SpillwaveSolutions/wiki_ticket_sdd
  commit: 3898aa810e225349667c0e88373d6378d1d4e5c0
---

# Idempotent ticket create, with duplicates reported and collapsed

**Status: proposed.** Release 2 (FR-018). Q-016 still asks whether duplicate reporting moves into release 1. A guarantee that the tracker never receives a second ticket is a non-goal (R-003, and the scope note in section 6).

The write-adrs to-do names TR-009 next to this decision. TR-009 is a different right: the holding worker decides what to change on an item it holds (ST-008), the coordinator may reverse it, and the change is recorded with the worker's name. It does not govern creating a ticket or closing a duplicate. The right that does is TR-011, Repair a duplicate tracker ticket (ST-010). This ADR follows TR-011. TR-009 stays with the parallel-edit work in HH-001.

## Context

Creating a tracker ticket is two steps. The dispatcher looks for a ticket it already made, and if it finds none it creates one. The lookup has three sources, in order: the folded `external.key`, the per-clone `last_pushed_key`, and a marker probe. The probe walks the tickets observe already listed and treats a body that carries `<!-- worklog:{ulid} -->` as an update, not a create. When two tickets carry the same marker, the earliest key wins.

The probe's own comment says what it does not cover. GitHub search lags a create by seconds, the listing is capped, and two sync runs that both observe no ticket can both create one. A failed listing on a clone with no push memory refuses to create (the #412 guard). A successful listing that is merely empty does not. After a create, the sync report's only hint is to run `worklog dedupe --dry-run` later.

Collapse already exists, as a separate command. `worklog dedupe` groups tickets that share a marker. A group that is all open or all closed is "agreed". A group with mixed status is a conflict and is not collapsed. Same title with different markers is low-confidence and is never collapsed. `--collapse-agreed` without `--dry-run` closes the losers and points the item at the survivor. The default dry run only prints what it would close. Sync does not call it.

The survivor rule is the folded key, else the remembered key, else the earliest key. The close comment is `duplicate of <key>`.

That is why duplicates are found late. The marker makes a later run idempotent once search can see the first ticket. It does not make the racing create idempotent, and nothing in the creating run says that two tickets now exist. The PRD records an earlier case: one rate limit left up to four duplicate issues (wiki_ticket_sdd issue 235, work item `01KYNHEV1BJ48RKWHTXCJYVRAF`). Parallel syncs in issue 430 make the race more likely (P-004).

FR-018 asks that the second of two creating runs report both tickets and the proposed survivor before the run ends, and that a run which cannot list tickets say that duplicates could not be checked. TR-011 says the agent proposes the survivor and the coordinator confirms the collapse. If the coordinator is unavailable, both tickets stay and the report keeps listing them. The closed duplicate can be reopened.

PRs #456, #457, and #458 did not change create, the marker probe, or dedupe.

## Decision

Do not make the tracker's create call atomic, and do not promise that a race creates one ticket. Idempotency stays the marker plus the three-source lookup, which already turns a later observation into an update. Add a check in the same run that created a ticket.

After a create, list tickets for that item's marker again, using the listing the probe already depends on.

- Two or more tickets carry the marker. The sync report names every key and the proposed survivor. The proposal uses the rule `pick_survivor` already uses: the folded key, else the remembered key, else the earliest key. The run does not close anything.
- The listing fails, is capped, or otherwise cannot be trusted. The report says duplicates could not be checked (FR-018). The #412 guard stays: a failed listing on a clone with no push memory still creates nothing.
- One ticket. No duplicate line.

Collapse stays `worklog dedupe --collapse-agreed`, and it stays off during sync. The agent proposes. The coordinator confirms (TR-011). Agreed groups only. A mixed open/closed group is shown and left alone. A title-only match is shown as low-confidence and left alone. If nobody confirms, both tickets stay open and the next sync report lists them again.

The scope sentence stands. The product reports the duplicate in the run it happened. It does not claim the tracker cannot create one.

## Consequences

- A race is visible in the run that lost it, with both links and a proposed survivor, which is the whole of FR-018. People stop discovering the extra ticket by commenting on the wrong one.
- Search lag can still create the second ticket (R-003). The mitigation is the report plus the existing collapse, not a lock the tracker does not offer. Q-009 measures how often the race fires today and how often it is reported. That count is still open.
- Sync must not grow an automatic close. Collapsing without a confirmation would violate TR-011, and it would close a ticket a person may already have commented on. The closed duplicate stays reopenable.
- The same-run list can still miss a ticket the search index has not caught. The honest output in that case is "could not be checked" or a later run's report, not a claim that the item has one ticket.
- Low-confidence title groups stay out of the automatic proposal. Two unrelated items that share a title must not be offered as duplicates.
- The create path's marker, the earliest-key rule, and `collapse_group` are reused. The new work is to run the group check at the end of a creating sync and to print the FR-018 lines, including the failure line. Today's hint ("if any might already exist, run dedupe") is weaker than a named pair of keys.
- TR-009 is unchanged. A holding worker's field edits and the coordinator's right to reverse them are not the mechanism that files or collapses a ticket.

## Code this is grounded in

Read at `3898aa810e225349667c0e88373d6378d1d4e5c0` on `main`. The plugin copy of the dispatcher matches `bin/wiki-ticket/sync_dispatch.py`.

- `bin/wiki-ticket/sync_dispatch.py` `remembered_key` (lines 282–317). Three sources. The comment at lines 295–303 is the race: search lags a create by seconds, a capped or failed listing misses tickets, and two syncers that both see no ticket can both create one. Existing duplicates wait for `worklog dedupe --collapse-agreed`.
- Lines 785–820. `op` is `update` when a key was remembered and `create` otherwise. The #412 guard (lines 786–793) skips creates only when the probe failed and the clone has no push memory.
- Lines 1073–1163. `group_duplicates`, `pick_survivor`, and `collapse_group`. Marker groups with two or more tickets are the duplicates. The survivor is the folded key, else the remembered key, else the earliest key (`_key_sort`, lines 1062–1071). Losers are closed with `duplicate of <survivor>`.
- Lines 1165–1221. `dedupe`. Agreed means every ticket in the group is closed or none is. Collapse runs only when asked and not as a dry run. Title groups are printed as never auto-collapsed.
- Lines 1471–1479. The sync report counts creates and suggests a later dry run. It does not name the other ticket.
- `adapters/github/adapter` `build_body` (lines 187–195) writes the marker the probe searches for. `cmd_pull` (lines 316–322) searches `worklog: in:body` with a limit of 1000, and logs when the cap is hit.

The PRD's citation of `remembered_key` (about lines 282–304 at `daa9a04`) matches this commit. The dispatcher and the GitHub adapter are unchanged since then.
