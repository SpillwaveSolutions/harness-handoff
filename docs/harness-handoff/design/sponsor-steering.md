---
title: Sponsor steering
status: draft
prd: ../prd.md
prd_version: "0.3.0"
traces: [FR-021, FR-022, FR-023, FR-024, FR-025, TR-015, TR-016, TR-017, TR-018, Q-006, OUT-005]
---

# Sponsor steering

Release 3, epic HH-E-003, journey J-003. The sponsor reads the tracker and the wiki, not agent transcripts.

Derived from PRD draft 0.3.0 and [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430).

## Recent activity

FR-021 is a read-only view over ticket events and checkpoints that already exist. The default window is 14 days. It shows who picked up what, status and priority changes, handoffs, and blockers, each linked to its ticket (WF-006). An empty window says "no handoffs, status changes or blockers in the last 14 days" (WF-008).

Issue 430 forbids a second, ever-growing activity log. This view does not add one. It does not wait on Q-006.

## Wiki notes

Q-006 decides whether FR-022 through FR-025 ship in release 3 or later (HH-S-Q006). The behavior, if they ship:

- A reader leaves a note on a published snapshot and receives an identifier (FR-022, TR-015). A note on a snapshot that has been replaced is answered by naming the newer snapshot.
- The coordinator turns open notes into a proposed change to the source document. Each part names the annotation it answers (FR-023, TR-016). A note that needs a decision becomes an open question naming that annotation, and the note stays open.
- The sponsor accepts or declines each part. A decline stores the reason. A decline with no reason is refused with "give a reason" (FR-024, TR-017). Only the sponsor makes that decision.
- Republish shows the source version, revision, and date. Unresolved notes stay on the new snapshot. A note whose paragraph was rewritten appears under "notes whose text moved" (FR-025, WF-007). The sponsor decides that a release is meaningful enough to republish (TR-018).

The ledger is keyed by snapshot, page, and anchor, so a republish does not drop a note whose text moved. The release 3 exit is zero unresolved annotations lost across at least three republishes.
