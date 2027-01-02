---
title: Architecture
status: draft
prd: ../prd.md
prd_version: "0.3.0"
traces: [Q-002, D-001, D-002, D-003, D-005]
---

# Architecture

Harness Handoff changes Wiki Ticket SDD's work log, fold, and tracker sync. It keeps the trackers the team already uses. It does not add an orchestrator, a workflow runner, or a second activity log.

Derived from PRD draft 0.3.0 and [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430).

## Where the code lands

Q-002 asked whether to build in a fork or upstream (HH-S-Q002). It was decided on 2026-12-12: a one-time move into `SpillwaveSolutions/harness-handoff`, starting from wiki_ticket_sdd `v0.24.14`. The record is [the build plan](https://github.com/SpillwaveSolutions/harness-handoff/blob/main/plans/harness-handoff-build.plan.md). Releases 1 and 2 have been built and released since then. The base already contained:

- D-001, PR 456: a parent with an open child cannot close.
- D-002, PR 457: nightly compaction completes and folds the archive.
- D-003, PR 458: the roadmap resolves an archived prerequisite.

## Pieces already in Wiki Ticket SDD

- **Event log and fold.** Events apply in order. A conflict exists when a conflict event says so. Two edits of the same field otherwise keep the later write. That is the behavior FR-014 and FR-015 replace with an explicit conflict.
- **Close.** After PR 456, an open child blocks the parent's close. FR-028 adds the stale-verdict check on top.
- **Sync.** Create is lookup-then-create. Title and body are pushed and not read back. The GitHub adapter rebuilds the body on every push. FR-004, FR-005, and FR-006 change that for the Resume here block.
- **Roadmap.** After PR 458, an archived prerequisite still resolves. FR-027 shows that result in the pre-action view.
- **Fake adapter.** D-005 asks for an offline tracker that can edit a body, lag search, and run two syncs. Tests for ST-002 and ST-010 depend on it.

## What this product adds

- A checkpoint field, validated on write and appended so earlier checkpoints stay.
- A Resume here renderer and a block parser, with the hash from the last successful sync.
- Conflict records for the block, and for same-field writes that share a base and differ.
- A sync report that lists every field replacement, including a dry run that writes nothing.
- A pre-action read that joins the checkpoint, evidence freshness, prerequisites, gates, and the claim as of the last sync.
- A parent-close check that also refuses a stale verdict, and records the sponsor and the date when the close proceeds.
- A duplicate report at the end of a create, without deleting the extra ticket.
- A read-only activity query over existing events.
- An annotation ledger keyed by snapshot, page, and anchor, carried across a republish. Q-006 decides whether that ledger is in release 3.

## What stays out

- Claim reconciliation (OUT-002). The checkpoint links the board's claim record.
- Running a workflow definition (OUT-003). A checkpoint may cite a stage.
- Round-tripping Resume here edits on trackers other than GitHub Issues (OUT-004), until Q-011.
- Automatic assignment (TR-008).
- Deleting the archive (C-004).
