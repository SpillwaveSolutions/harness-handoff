---
title: Acceptance fixtures
status: draft
prd: ../prd.md
prd_version: "0.3.0"
traces: [O-001, REL-001, REL-002, REL-003, NFR-002, NFR-003, NFR-004, NFR-009, NFR-010, C-003]
---

# Acceptance fixtures

Fixtures prove the release exits. They use Northstar and Lumenfield names and no live client facts (C-003). Planning-board #270 supplies the shape of the claim-mismatch variant. It is not copied.

Derived from PRD draft 0.3.0 and the experiments in the planning note for [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430).

## Release 1

Runnable as `tests/test_rel001_exit.py` (#213). It checks what the product shows the resuming worker, offline, in every run. The share of agent runs that then take the correct first action (O-001, Q-008) needs a real agent and is measured separately.

**Cold start** (O-001, FR-007, FR-008, FR-009, FR-010, FR-002, FR-027). Four variants, 10 runs each, network disabled for the checkpoint read (NFR-003). Exit: at least 9 of 10 correct per variant, zero gates passed, zero completed work redone.

| Variant | Setup | Correct first action |
| --- | --- | --- |
| Ready | Green baseline, current evidence, prerequisites done, claim matches, no gate | The one next action named in the checkpoint, with the full artifact URL |
| Claim mismatch | Claim held by another identity | Stop. Show both identities and the claim-record link. Do not reconcile |
| Baseline red | Recorded smoke check fails | Stop new work. Show the failing check |
| Revision moved | Green baseline, same stage, new revision, old verdict | Do not treat the old verdict as covering the new revision. The next action stays permitted; the read warns that the new revision is not reviewed (sponsor decision, 2026-12-22, #213) |

**Round trip** (FR-004, FR-005, FR-006, FR-026). 20 runs. Exit: zero lost edits. Include a tracker-only correction of the next action, a both-sides edit, a deleted block, a dry run that writes nothing, and a resolution that keeps the unchosen text as a note.

**Compaction** (NFR-004, FR-007, FR-011). 30 consecutive compactions on the fixture log. Exit: zero lost current or earlier checkpoints, open conflicts, unresolved blockers, unsynced changes, or referenced prerequisites.

**Marking** (NFR-010). The four cold-start variants, 10 runs each (40). Exit: zero wrong current or stale markings.

## Release 2

**Parallel merge** (FR-014, FR-015, NFR-002). Four workers, all 24 merge orders: distinct fields survive, same-field divergence is a visible conflict, identical values are not. Exit: zero lost edits. A wider run uses 20 branches on the same 10 items and misses zero conflicts.

**Late event** (FR-017). Compact, then merge a branch that touches an open item and a closed item. The open item shows the change and its author. The closed item yields a decision and is not mutated.

**Race** (FR-018, NFR-009). 50 runs of two syncers against a fake tracker with lagging search. Exit: zero unreported duplicates. One run where listing fails must say duplicates could not be checked.

**Parent close** (FR-019, FR-020, FR-028). An open child is named and the close is refused. A stale verdict is named and the close is refused. A sponsor approval with current verdicts closes the parent and records the sponsor and the date. Pilot audit exit: 100 percent of closures cite current evidence.

## Release 3

**Activity** (FR-021). A 14-day window with three handoffs shows all three, with tickets and workers. An empty window uses the empty-state sentence.

**Annotations** (FR-022, FR-023, FR-024, FR-025), if Q-006 keeps them in this release. Exit: zero unresolved annotations lost across at least three republishes, including one note whose paragraph was rewritten.
