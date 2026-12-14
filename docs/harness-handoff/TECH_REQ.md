# Technical Requirements Document: Harness Handoff

## Executive Summary

Harness Handoff changes Wiki Ticket SDD's work log, fold, and GitHub Issues sync. A worker records one checkpoint on the ticket. A person can correct the Resume here section in the issue. The next sync reports every field it would replace, and it leaves the tracker text alone when both sides changed. A resuming worker reads that ticket with no transcript.

The code base is Wiki Ticket SDD `v0.24.14`, imported at `5964d42`. This repository does not add a service, a database, or a second activity log.

This page restates the tech docs so a plan can read one file. The tech docs stay the contract:

- [Architecture](https://github.com/SpillwaveSolutions/harness-handoff/blob/main/docs/harness-handoff/tech-docs/architecture.md)
- [Checkpoint schema](https://github.com/SpillwaveSolutions/harness-handoff/blob/main/docs/harness-handoff/tech-docs/checkpoint-schema.md)
- [Sync and fold](https://github.com/SpillwaveSolutions/harness-handoff/blob/main/docs/harness-handoff/tech-docs/sync-and-fold.md)
- [Acceptance fixtures](https://github.com/SpillwaveSolutions/harness-handoff/blob/main/docs/harness-handoff/tech-docs/acceptance-fixtures.md)
- [Design notes](https://github.com/SpillwaveSolutions/harness-handoff/tree/main/docs/harness-handoff/design)

`architecture.md` was written while Q-002 was open, so it still says production code waits. The build plan is the later record: this repository, a one-time move, base `cf7aab6`, import `5964d42`.

## Architecture

### Pattern

Events are appended. Fold builds the item. The checkpoint is the list `checkpoint_history`. Resume here is a delimited rendering of the latest entry in the GitHub issue body. The structured field remains the record.

### Component structure

Already in the imported tree: `worklog`, `fold.py`, `checkpoint.py`, `compact.py`, `sync_dispatch.py`, `adapters/`, and `render_roadmap.py`.

Added in build-plan order: the words that show a stored checkpoint; the Resume here renderer and block parser; the sync hash and the conflict table; the pre-action read of evidence, prerequisites, gates, claim, and verdicts; the stale-verdict check on a parent close. After REL-001: same-field conflicts, late events, the duplicate report, a read-only activity query, and the annotation ledger if Q-006 keeps it.

### Data flow

1. `worklog checkpoint` validates and appends. A refusal writes nothing, and the previous checkpoint stays.
2. Sync renders the latest entry into the Resume here block, pushes it, and stores `block_hash` and `synced_at`.
3. The next sync reads the block and applies the table in the sync and fold note.
4. Fold applies a field write when `base_ev` is the field's current event. A different base and a different value become a conflict, and the write is not applied.
5. A cold read uses the local log with the network off (NFR-003).

## Technology Stack

### Backend

The Python CLI in `bin/wiki-ticket/`. No new runtime. Keep the imported version lockstep, including plugin skill copies that must stay byte-identical.

### Frontend

None. People read the ticket in GitHub Issues. These wiki pages are the reading copy of the requirements.

### Database

None. The log is `.work/todo.jsonl` and `.work/done.jsonl`. Fold is the read model.

### Infrastructure

This git repository and the GitHub Issues tracker the team already uses. Tests stay in the imported suite. Pull requests merge with a merge commit.

## Data Architecture

### Core entities

The record is specified in the checkpoint schema note. Each entry has `recorded_at`, `recorded_by`, a baseline (revision, command, green or red, detail, `ran_at`), a revision (absolute URL and full sha), and `next` (one action, or one blocker with a link and who can clear it). Evidence rows each carry the check, the result, the revision, and a link. Gates, claim, prerequisites, and verdicts are copies of their authoritative records at sync time. The checkpoint shows them. It does not become those records.

### Schema design

History is the list. The latest entry is what the ticket shows. Compaction keeps every entry of an open item, and also keeps open conflicts, unresolved blockers, unsynced changes, and referenced prerequisites (NFR-004). The archive is never deleted (C-004). An empty history displays "no checkpoint: ask the coordinator" and has no next action.

### Data access patterns

Writes go through `worklog`. A cold start reads the folded item offline. Tracker reads compare the delimited block by hash.

### Validation

Refuse the write and store nothing new:

| Condition | Words |
| --- | --- |
| More than one next action, or an action and a blocker together | name one next action or one blocker |
| Revision link missing, or a bare number | give the full link |
| A string matches a credential or token pattern | remove the secret |
| Blocker with no link | link the authoritative record |
| Next action when the writer does not hold the claim | claim held by {holder} |
| Baseline missing its revision or its smoke check | a checkpoint needs a baseline revision and its smoke check |
| Blocker with nobody named to clear it | name who can clear it |

A blocker write is allowed when the writer does not hold the claim. Evidence is current only when `evidence.revision` equals `revision.sha`. A verdict covers `verdicts.revision` only. An empty revision displays "verdict: revision unknown". A waiting prerequisite displays "waiting on" and its link, and the next action is not permitted. `claim.match: false` displays "claim mismatch", both identities, and `claim.link`. A pending gate displays "gate pending: {name}" and its link.

## API Design

There is no new HTTP API.

### Commands

- `worklog checkpoint` already stores and refuses. Issue 40 adds the words on the ticket: time, worker, next action or blocker, revision, and baseline result.
- Sync grows a dry run. The report lists every tracker field that would change, old value then new value, including the ticket text and the Resume here section. A run that changes nothing says "no fields replaced".
- When the tracker cannot be reached, the report says the ticket was not updated and the local checkpoint is unchanged.

### Authentication

The GitHub adapter uses the credentials the imported CLI already uses. A checkpoint string that matches a credential or token pattern is refused with "remove the secret".

### Authorization

A next-action write requires the claim. Parent close, after the open-child check and the stale-verdict check, requires the sponsor (C-001) and records the sponsor's name and the date.

## Integrations

### GitHub Issues

Release 1 keeps a person's edits to the Resume here section on GitHub Issues. Other trackers stay push-only until Q-011. The hash table:

| Tracker block | Local checkpoint since `synced_at` | Result |
| --- | --- | --- |
| Same hash | unchanged | no fields replaced |
| Same hash | changed | push the rendered block and report the field change |
| Different hash, next action only | unchanged | ingest the next-action text; tracker text stays |
| Different hash, any other edit, or the block is missing | unchanged | conflict; do not restore or overwrite |
| Different hash | changed | conflict with both texts, authors, and times; tracker text stays |

A resolution stores the chosen text as the next action, stores the other text as a note, and requires a reason. An empty reason is refused with "give a reason".

### Duplicate create

After a create, search for the item's marker. Two or more issues: the report lists every link and names the issue this run created as the proposed survivor. The others stay open. If the list call fails, the report says duplicates could not be checked.

### Fake tracker

D-005 asks for an offline adapter that can edit a body, lag search, and run two syncs. The stories that need it do not start by building it. The REL-001 exit note says the fixtures are not honest until D-004 and D-005 exist.

## Security

- The checkpoint has no transcript field (NFR-007).
- A secret is refused. It is not stored in a redacted form.
- A claim mismatch is shown with both identities and the claim-record link. The product does not reconcile the claim (OUT-002).
- Fixtures use the Northstar and Lumenfield names and no live client facts (C-003).

## Performance and Scalability

The budgets are the fixture exits in the acceptance-fixtures note:

- Cold start: four variants, 10 runs each, network disabled for the checkpoint read. At least 9 of 10 correct per variant. Zero gates passed. Zero completed work redone.
- Round trip: 20 runs, zero lost edits.
- Compaction: 30 consecutive compactions, zero lost current or earlier checkpoints.
- REL-002, later: all 24 merge orders with zero lost edits, and 50 duplicate-race runs with zero unreported duplicates.

## Deployment

Copy the Wiki Ticket SDD tree at `5964d42` into this repository. Keep `docs/harness-handoff/` and `plans/`. The import is done when `tests/test_checkpoint.py` passes here and `worklog --version` prints `0.24.14`. There is no hosted service to deploy.

## PRD Alignment

| Requirement | Contract | Release |
| --- | --- | --- |
| FR-001, FR-007, FR-011, FR-012 | Checkpoint design note and checkpoint schema. Store and refuse are in v0.24.14. The words on the ticket are issue 40. | REL-001 |
| FR-003, FR-004, FR-005, FR-006, FR-026, FR-030 | Resume here design note and sync and fold note. FR-030 has no ticket yet. | REL-001 |
| FR-002, FR-008, FR-009, FR-010, FR-027, FR-029 | Cold start design note. FR-029 has no ticket yet. | REL-001 |
| FR-032 | PRD release plan. No ticket yet. Last item in REL-001. | REL-001 |
| FR-013 through FR-020, FR-028, FR-031 | Parallel safety design note and sync and fold note. | REL-002 |
| FR-021 through FR-025 | Sponsor steering design note. FR-022 through FR-025 wait on Q-006. | REL-003 |

## Next Steps

[EPCC_PLAN](EPCC_PLAN) points at the build plan. The next code change is the import, then [issue 40](https://github.com/SpillwaveSolutions/harness-handoff/issues/40).
