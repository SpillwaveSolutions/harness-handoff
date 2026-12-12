---
id: harness-handoff-constraints
kind: constraints
schema: prd-forge/constraints@1
title: Constraints
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 9
order: 100
score: 95
blocking: 0
graded: 2026-12-12
constraints:
  - id: C-001
    category: policy
    statement: >-
      Only the sponsor applies the Ready label or approves a parent close, a release or a PRD; agents give verdicts, never approvals.
    authority: >-
      planning-board label 'ready' ('Rick only: this work ticket may be claimed'), and planning-board issue 430: 'Leave it unassigned and not Ready while Rick adds feedback.' The approval half is the same issue: 'the agent converts them into a proposed Git diff, humans review the changes, and the next meaningful release republishes the snapshot.'
    verification: >-
      List the board's Ready label events and the parent-close approvals in the pilot with who applied each; entries not by the sponsor must be 0.
    applies_to: [FR-010, FR-020]
    nfr: [NFR-010]
  - id: C-002
    category: policy
    statement: >-
      A board review must come from an agent or person that did not write the work under review.
    authority: >-
      planning-board PR 117 body: 'A board review of this PR must come from an agent that did not write the spec.'
    verification: >-
      For each verdict in the pilot, compare the reviewer with the work's author; matches must be 0.
    applies_to: [FR-019]
  - id: C-003
    category: policy
    statement: >-
      Public samples and fixtures use the Northstar and Lumenfield sample names, and carry no live client facts.
    authority: >-
      Workspace rule second-brain.mdc, rule 8: 'Public samples stay Northstar / Lumenfield. No live client facts in public packs.'
    verification: >-
      Review every public fixture before release for client names and facts; count must be 0.
    applies_to: [FR-001]
  - id: C-004
    category: policy
    statement: >-
      The archive of closed items is never deleted. Compaction keeps an open ticket's current snapshot, including its current checkpoint and the earlier checkpoints in the ticket's history, and keeps a closed ticket's last snapshot. It may replace an older snapshot of that same closed item with the newest. It does not keep every folded-away event line.
    authority: >-
      Wiki Ticket SDD worklog spec (docs/worklog-spec.md) retention rule, step 7 ('Never delete') and step 8, and issue 430: 'Don't ... assume the current permanent archive can be deleted.'
    verification: >-
      Before and after each compaction in the pilot, fold the work log, the done file and the archive together; every item's state must be unchanged and no closed item may be missing (the worklog spec's step 8 invariant). Each open item's current checkpoint and the earlier checkpoints in its history are still readable (FR-007).
    applies_to: [FR-007, FR-017, FR-031]
    nfr: [NFR-004]
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-nonfunctional-requirements, kind: nonfunctional-requirements, path: ./09-nonfunctional-requirements.md, title: "Non-functional requirements" }
  next: { id: harness-handoff-decision-rights, kind: decision-rights, path: ./11-decision-rights.md, title: "Decision rights and trust rules" }
---

# Constraints

Four rules imposed on the product from outside it: two by the planning board, one by the organization's workspace rules, one by the sponsor's direction in issue 430.

| ID | Statement | Authority |
| --- | --- | --- |
| C-001 | Only the sponsor applies the Ready label or approves a parent close, a release or a PRD; agents give verdicts, never approvals. | planning-board label 'ready' ('Rick only: this work ticket may be claimed'); issue 430: 'Leave it unassigned and not Ready while Rick adds feedback' and 'humans review the changes' |
| C-002 | A board review must come from an agent or person that did not write the work under review. | planning-board PR 117 body: 'A board review of this PR must come from an agent that did not write the spec.' |
| C-003 | Public samples and fixtures use the Northstar and Lumenfield sample names, and carry no live client facts. | Workspace rule second-brain.mdc, rule 8: 'Public samples stay Northstar / Lumenfield. No live client facts in public packs.' |
| C-004 | The archive of closed items is never deleted. Compaction keeps the current snapshot, including the ticket's history, and a closed ticket's last snapshot. | Worklog spec steps 7 and 8, and issue 430: 'Don't ... assume the current permanent archive can be deleted.' |

## C-001 — Only the sponsor applies the Ready label or approves a parent close, a release or a PRD; agents give verdicts, never approvals.

Verification: List the board's Ready label events and the parent-close approvals in the pilot with who applied each; entries not by the sponsor must be 0.

## C-002 — A board review must come from an agent or person that did not write the work under review.

Verification: For each verdict in the pilot, compare the reviewer with the work's author; matches must be 0.

## C-003 — Public samples and fixtures use the Northstar and Lumenfield sample names, and carry no live client facts.

Verification: Review every public fixture before release for client names and facts; count must be 0.

## C-004 — The archive of closed items is never deleted.

Verification: Before and after each compaction in the pilot, fold the work log, the done file and the archive together; every item's state must be unchanged and no closed item may be missing (the worklog spec's step 8 invariant).

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### C-001

**Statement:** Only the sponsor applies the Ready label or approves a parent close, a release or a PRD; agents give verdicts, never approvals.

**Category:** policy

**Authority:** planning-board label 'ready' ('Rick only: this work ticket may be claimed'), and planning-board issue 430: 'Leave it unassigned and not Ready while Rick adds feedback.' The approval half is the same issue: 'the agent converts them into a proposed Git diff, humans review the changes, and the next meaningful release republishes the snapshot.'

**Verification:** List the board's Ready label events and the parent-close approvals in the pilot with who applied each; entries not by the sponsor must be 0.

**Applies to:** FR-010, FR-020

**Nfr:** NFR-010

### C-002

**Statement:** A board review must come from an agent or person that did not write the work under review.

**Category:** policy

**Authority:** planning-board PR 117 body: 'A board review of this PR must come from an agent that did not write the spec.'

**Verification:** For each verdict in the pilot, compare the reviewer with the work's author; matches must be 0.

**Applies to:** FR-019

### C-003

**Statement:** Public samples and fixtures use the Northstar and Lumenfield sample names, and carry no live client facts.

**Category:** policy

**Authority:** Workspace rule second-brain.mdc, rule 8: 'Public samples stay Northstar / Lumenfield. No live client facts in public packs.'

**Verification:** Review every public fixture before release for client names and facts; count must be 0.

**Applies to:** FR-001

### C-004

**Statement:** The archive of closed items is never deleted. Compaction keeps an open ticket's current snapshot, including its current checkpoint and the earlier checkpoints in the ticket's history, and keeps a closed ticket's last snapshot. It may replace an older snapshot of that same closed item with the newest. It does not keep every folded-away event line.

**Category:** policy

**Authority:** Wiki Ticket SDD worklog spec (docs/worklog-spec.md) retention rule, step 7 ('Never delete') and step 8, and issue 430: 'Don't ... assume the current permanent archive can be deleted.'

**Verification:** Before and after each compaction in the pilot, fold the work log, the done file and the archive together; every item's state must be unchanged and no closed item may be missing (the worklog spec's step 8 invariant). Each open item's current checkpoint and the earlier checkpoints in its history are still readable (FR-007).

**Applies to:** FR-007, FR-017, FR-031

**Nfr:** NFR-004

<!-- /prd-forge:details -->
