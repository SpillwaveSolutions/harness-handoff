---
title: Resume here sync
status: draft
prd: ../prd.md
prd_version: "0.3.0"
traces: [FR-003, FR-004, FR-005, FR-006, FR-018, FR-026, NFR-009, OUT-004, Q-003, D-005]
---

# Resume here sync

People read the ticket in GitHub Issues. The checkpoint renders into a delimited **Resume here** section in the issue body (WF-001). The structured field on the item remains the record the resuming worker trusts after a round trip.

Derived from PRD draft 0.3.0 and [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430).

## Which tracker

Release 1 keeps a person's edits to the Resume here section for GitHub Issues only (OUT-004). Other trackers stay push-only until Q-011 says a section of ticket text can round-trip there.

Q-003 is open. The acceptance for FR-005 is the read-back path: a correction made in the tracker, with no later worker edit, is still there after the next sync, and the resuming worker reads it. A push-only refusal of tracker edits would fail that acceptance. Build read-back unless the sponsor's answer to Q-003 says otherwise (HH-S-Q003).

## The block

The section is delimited so a person can edit the next action in the tracker and the next sync can find the same block. WF-001 shows author, time, baseline, the artifact's full link and exact revision, one next action or a linked blocker, and evidence with the revision each row ran on.

On each successful push, store the block's hash and the tracker revision that push wrote.

## What a sync reports

Before replacing any tracker field, including the ticket text and the Resume here section, the report lists each field with its old value and its new value (FR-006, WF-003). A preview writes nothing. A run that changes no field says "no fields replaced".

If the tracker cannot be reached, the report says the ticket was not updated and the local checkpoint is unchanged (FR-003).

Every overwrite, conflict, and duplicate appears in the run that caused it (NFR-009).

## Conflicts and corrections

- Both sides changed the block since the last sync: open a conflict with both texts, their authors, and their times, and leave the tracker text unchanged (FR-004).
- Only the worker changed it: write the worker's text and do not open a conflict (FR-004).
- Only the tracker changed the next action: keep that correction and let the resuming worker read it (FR-005). Any other edit inside the block, and a deletion of the whole block, is a conflict. A missing block is not restored silently (FR-005).
- Resolving a Resume here conflict chooses which text stands, keeps the other as a note, and requires a reason. The sync report records who chose and why (FR-026). A resolution that drops the other text is refused with "keep the other text as a note" (FR-030). When the remote text is the sponsor's, the holding worker cannot make their own text stand: the sponsor's text stays and the worker's text is the note (TR-002). A resolution with no reason, including a reason that is only whitespace, is refused with "give a reason". The report says the conflict is still open and both texts remain. Another field still resolves without a reason.

## Duplicates

Two syncers can both create a ticket for one item, because create is lookup-then-create and the tracker's search can lag. The product does not promise that a duplicate never appears. The same run reports both links and which ticket it proposes to keep, or it says duplicates could not be checked (FR-018, TR-009). The proposal does not close or delete the other ticket. The coordinator repairs it.

The offline fake tracker has to simulate an edited body, search lag, and two overlapping sync runs (D-005). That adapter is a dependency of ST-002 and ST-010, requested by 2027-02-01.
