---
title: Parallel safety
status: draft
prd: ../prd.md
prd_version: "0.3.0"
traces: [FR-013, FR-014, FR-015, FR-016, FR-017, FR-019, FR-020, FR-028, NFR-002, C-001, C-002, C-004, TR-008, Q-005, Q-016, D-001, D-002, D-003]
---

# Parallel safety

Release 2, epic HH-E-002, journey J-002. Q-016 asked whether any of FR-013 through FR-020 and FR-028 must move into release 1 (HH-S-Q016). It was decided in December 2026: FR-013 through FR-017 count toward release 1, and FR-018 through FR-020 and FR-028 stayed in release 2. All of them are built.

Derived from PRD draft 0.3.0 and [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430).

## Already delivered upstream

The tree this work started from already contained:

- **D-001, PR 456.** Closing a parent is refused while a child is open.
- **D-002, PR 457.** Nightly compaction runs green and folds the archive.
- **D-003, PR 458.** The roadmap resolves a prerequisite that has moved to the archive.

FR-028 extends the close guard. It does not re-implement PR 456.

## Delegate

The coordinator creates subtasks under a parent. Each child names the parent, a holder, and an empty checkpoint (FR-013). An unknown holder is refused and the name is shown. The product records the assignment the sponsor decided. It does not choose the holder (TR-008).

## Combine

A field write carries the event id of the write it replaced.

- Distinct fields both survive, in either fold order, and the report names who made each (FR-014).
- Two different values that share a base are a conflict: both values, both authors, both times, and neither value is applied (FR-015, WF-004). The same value written twice is not a conflict.
- If one worker's changes cannot be read, the combine applies nothing and names that worker (FR-014).
- The coordinator resolves a conflict by choosing a value and giving a reason (FR-016). The refusal for a missing reason is "give a reason". The sponsor may override the choice.
- A change that arrives after compaction lands on an item that is still open, with its author (FR-017). If the item has since closed, the change is not applied. It waits as a decision naming the item, the change, and the author. Archive history stays (C-004).

The scale check is 20 branches touching the same 10 items, with no conflict missed (NFR-002). The acceptance fixture is all 24 merge orders of four workers, and zero lost edits.

The same-field rule above is the design the stories implement. An ADR for FR-014 and FR-015 may replace it. That ADR is owned elsewhere. Do not invent a second mechanism in the tasks.

## Review and close

The reviewer sees evidence for the revision named in the review request, marked current or stale (FR-019, WF-005). No matching row says "no evidence for" that revision. The reviewer is not the author of the work (C-002). A verdict covers that revision only.

Before a parent close, the sponsor sees each subtask's state, its verdict and the revision that verdict covers, and whether its evidence is current (FR-020). A subtask with no verdict shows "no verdict".

Close is refused while any subtask is open, or while a verdict covers an older revision, and the report names that subtask (FR-028). When every subtask is done on a current verdict and the sponsor approves, the parent closes with the sponsor's name and the date. An agent identity is not that approval (C-001).

A parent closed in the tracker is the one exception (US-042, EQ-004). **Decided 2026-12-22 by the sponsor:** accept the close and report it. Sync closes the parent here too, records that the tracker closed it, and reports each subtask that was not ready, the missing approval, and how to undo the close. Holding the close for approval was the alternative. It would have left the tracker and the log out of step.

Q-005 asks whether every close, not only a parent's, must cite evidence when the item has acceptance criteria (HH-S-Q005). Either way, FR-028 refuses a stale parent close made here with `worklog close`. A close made in the tracker is the exception above: sync accepts and reports it.
