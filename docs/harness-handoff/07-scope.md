---
id: harness-handoff-scope
kind: scope
schema: prd-forge/scope@1
title: Scope
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 6
order: 70
score: 92
blocking: 0
graded: 2026-12-12
release: REL-001
release_line: >-
  J-001 ST-001 through ST-006: one ticket handed from a holding worker to a resuming worker, from recording a checkpoint, through a person correcting it in the tracker, to the next permitted action or a named blocker. Claim reconciliation at ST-005 happens outside the product.
in_scope:
  - id: IN-001
    summary: >-
      Record a checkpoint on the ticket, one next action or blocker, evidence tied to revisions
    journey_stage: ST-001
    requirements: [FR-001, FR-032]
  - id: IN-002
    summary: >-
      Sync the checkpoint as a Resume here section, report every replaced field, show and resolve conflicts
    journey_stage: ST-002
    requirements: [FR-003, FR-004, FR-006, FR-026, FR-030]
  - id: IN-003
    summary: >-
      Keep a tracker reader's correction to the Resume here section
    journey_stage: ST-003
    requirements: [FR-005]
  - id: IN-004
    summary: >-
      Read the checkpoint cold after compactions and round trips, and re-run the baseline smoke check
    journey_stage: ST-004
    requirements: [FR-007, FR-008]
  - id: IN-005
    summary: >-
      Mark evidence, verdicts and approvals by revision; show prerequisites, gates and claim mismatches before acting
    journey_stage: ST-005
    requirements: [FR-002, FR-009, FR-010, FR-027, FR-029]
  - id: IN-006
    summary: Act and record a new checkpoint, or stop at a linked blocker
    journey_stage: ST-006
    requirements: [FR-011, FR-012]
out_of_scope:
  - id: OUT-001
    summary: >-
      Parallel safety, journey J-002 (FR-013 to FR-020, FR-028 and FR-031): keeping distinct-field changes, showing and resolving same-field conflicts, keeping a late change to an open item, refusing to apply a late change to a closed item, reporting duplicate tracker tickets, and closing a parent on current evidence
    revisit: >-
      Release 2, straight after release 1 exits; Q-016 asks whether any of it must move into release 1.
  - id: OUT-005
    summary: >-
      Recent activity (J-003, FR-021, ST-013 and ST-018) and the wiki annotation loop (J-004, FR-022 to FR-025)
    revisit: Release 3; Q-006 decides whether the annotation loop is in release 3 or later.
  - id: OUT-002
    summary: >-
      Reconciling a claim mismatch; the checkpoint reports the mismatch and links the board's claim record, and the board's own process reconciles it
    revisit: If Q-007 puts claim reconciliation in scope.
  - id: OUT-003
    summary: >-
      Running a workflow definition (factory) or adopting a workflow-spec adapter; a checkpoint may carry an optional reference to a workflow stage
    revisit: When a second consumer needs a workflow definition read by the product.
  - id: OUT-004
    summary: >-
      Keeping tracker edits to the Resume here section for trackers other than GitHub Issues
    revisit: >-
      When Q-011 confirms which of Jira, Azure DevOps and Linear can round-trip a section of ticket text.
non_goals:
  - statement: We are not adding another permanent log of agent activity.
    reason: >-
      Issue 430 forbids an ever-growing second log; the checkpoint and the existing ticket history are enough, and recent activity is a view over them.
  - statement: "We are not replacing the team's tracker or its connectors."
    reason: >-
      Rick already uses GitHub Issues, Jira and Azure DevOps successfully; the PRD preserves what works.
  - statement: We are not deleting the archive or any closed history.
    reason: Issue 430 says not to assume the permanent archive can be deleted.
  - statement: We are not making the checkpoint an approval or a claim.
    reason: >-
      Approvals and claims keep their authoritative records; the checkpoint only reports them.
  - statement: We are not guaranteeing that a tracker can never receive a duplicate ticket.
    reason: >-
      The tracker's own search lag makes that impossible to promise; the product promises the duplicate is reported in the same run.
  - statement: We are not assigning work automatically.
    reason: >-
      The coordinator proposes and the sponsor decides assignment (TR-008); the product records it.
outside_product:
  - stage: ST-005
    workaround: >-
      A claim mismatch is reconciled through the planning board's supported claim process; the resuming worker stops and links it.
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-scenarios, kind: scenarios, path: ./06-scenarios.md, title: "Scenarios" }
  next: { id: harness-handoff-functional-requirements, kind: functional-requirements, path: ./08-functional-requirements.md, title: "Functional requirements" }
  related:
    - { id: harness-handoff-journeys, kind: journeys, path: ./05-user-journeys.md, title: "User journeys" }
    - { id: harness-handoff-functional-requirements, kind: functional-requirements, path: ./08-functional-requirements.md, title: "Functional requirements" }
    - { id: harness-handoff-release-plan, kind: release-plan, path: ./14-release-plan.md, title: "Release plan" }
---

# Scope

Release 1 completes the golden thread, J-001, end to end. Parallel safety (J-002) is release 2 and sponsor steering (J-003) is release 3; Q-016 asks whether any of J-002 must move forward.

## In scope

| ID | Stage | Requirements | Summary |
| --- | --- | --- | --- |
| IN-001 | ST-001 | FR-001 | Record a checkpoint on the ticket, one next action or blocker, evidence tied to revisions |
| IN-002 | ST-002 | FR-003, FR-004, FR-006, FR-026 | Sync the checkpoint as a Resume here section, report every replaced field, show and resolve conflicts |
| IN-003 | ST-003 | FR-005 | Keep a tracker reader's correction to the Resume here section |
| IN-004 | ST-004 | FR-007, FR-008 | Read the checkpoint cold after compactions and round trips, and re-run the baseline smoke check |
| IN-005 | ST-005 | FR-002, FR-009, FR-010, FR-027 | Mark evidence, verdicts and approvals by revision; show prerequisites, gates and claim mismatches before acting |
| IN-006 | ST-006 | FR-011, FR-012 | Act and record a new checkpoint, or stop at a linked blocker |

## Out of scope

| ID | Summary | Revisit |
| --- | --- | --- |
| OUT-001 | Parallel safety, journey J-002 (FR-013 to FR-020 and FR-028): keeping distinct-field changes, showing and resolving same-field conflicts, keeping late updates across compactions, reporting duplicate tracker tickets, and closing a parent on current evidence | Release 2, straight after release 1 exits; Q-016 asks whether any of it must move into release 1. |
| OUT-005 | Recent activity view and the wiki annotation loop, journey J-003 (FR-021 to FR-025) | Release 3; Q-006 decides whether the annotation loop is in release 3 or later. |
| OUT-002 | Reconciling a claim mismatch; the checkpoint reports the mismatch and links the board's claim record, and the board's own process reconciles it | If Q-007 puts claim reconciliation in scope. |
| OUT-003 | Running a workflow definition (factory) or adopting a workflow-spec adapter; a checkpoint may carry an optional reference to a workflow stage | When a second consumer needs a workflow definition read by the product. |
| OUT-004 | Keeping tracker edits to the Resume here section for trackers other than GitHub Issues | When Q-011 confirms which of Jira, Azure DevOps and Linear can round-trip a section of ticket text. |

## Non-goals

- We are not adding another permanent log of agent activity. Issue 430 forbids an ever-growing second log; the checkpoint and the existing ticket history are enough, and recent activity is a view over them.
- We are not replacing the team's tracker or its connectors. Rick already uses GitHub Issues, Jira and Azure DevOps successfully; the PRD preserves what works.
- We are not deleting the archive or any closed history. Issue 430 says not to assume the permanent archive can be deleted.
- We are not making the checkpoint an approval or a claim. Approvals and claims keep their authoritative records; the checkpoint only reports them.
- We are not guaranteeing that a tracker can never receive a duplicate ticket. The tracker's own search lag makes that impossible to promise; the product promises the duplicate is reported in the same run.
- We are not assigning work automatically. The coordinator proposes and the sponsor decides assignment (TR-008); the product records it.

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

**Release:** REL-001

**Release line:** J-001 ST-001 through ST-006: one ticket handed from a holding worker to a resuming worker, from recording a checkpoint, through a person correcting it in the tracker, to the next permitted action or a named blocker. Claim reconciliation at ST-005 happens outside the product.

**Non-goals:**

- **Statement:** We are not adding another permanent log of agent activity.
  - **Reason:** Issue 430 forbids an ever-growing second log; the checkpoint and the existing ticket history are enough, and recent activity is a view over them.
- **Statement:** We are not replacing the team's tracker or its connectors.
  - **Reason:** Rick already uses GitHub Issues, Jira and Azure DevOps successfully; the PRD preserves what works.
- **Statement:** We are not deleting the archive or any closed history.
  - **Reason:** Issue 430 says not to assume the permanent archive can be deleted.
- **Statement:** We are not making the checkpoint an approval or a claim.
  - **Reason:** Approvals and claims keep their authoritative records; the checkpoint only reports them.
- **Statement:** We are not guaranteeing that a tracker can never receive a duplicate ticket.
  - **Reason:** The tracker's own search lag makes that impossible to promise; the product promises the duplicate is reported in the same run.
- **Statement:** We are not assigning work automatically.
  - **Reason:** The coordinator proposes and the sponsor decides assignment (TR-008); the product records it.

**Outside product:**

- **Stage:** ST-005
  - **Workaround:** A claim mismatch is reconciled through the planning board's supported claim process; the resuming worker stops and links it.

### In scope in detail

#### IN-001

**Summary:** Record a checkpoint on the ticket, one next action or blocker, evidence tied to revisions

**Journey stage:** ST-001

**Requirements:** FR-001, FR-032

#### IN-002

**Summary:** Sync the checkpoint as a Resume here section, report every replaced field, show and resolve conflicts

**Journey stage:** ST-002

**Requirements:** FR-003, FR-004, FR-006, FR-026, FR-030

#### IN-003

**Summary:** Keep a tracker reader's correction to the Resume here section

**Journey stage:** ST-003

**Requirements:** FR-005

#### IN-004

**Summary:** Read the checkpoint cold after compactions and round trips, and re-run the baseline smoke check

**Journey stage:** ST-004

**Requirements:** FR-007, FR-008

#### IN-005

**Summary:** Mark evidence, verdicts and approvals by revision; show prerequisites, gates and claim mismatches before acting

**Journey stage:** ST-005

**Requirements:** FR-002, FR-009, FR-010, FR-027, FR-029

#### IN-006

**Summary:** Act and record a new checkpoint, or stop at a linked blocker

**Journey stage:** ST-006

**Requirements:** FR-011, FR-012

### Out of scope in detail

#### OUT-001

**Summary:** Parallel safety, journey J-002 (FR-013 to FR-020, FR-028 and FR-031): keeping distinct-field changes, showing and resolving same-field conflicts, keeping a late change to an open item, refusing to apply a late change to a closed item, reporting duplicate tracker tickets, and closing a parent on current evidence

**Revisit:** Release 2, straight after release 1 exits; Q-016 asks whether any of it must move into release 1.

#### OUT-005

**Summary:** Recent activity (J-003, FR-021, ST-013 and ST-018) and the wiki annotation loop (J-004, FR-022 to FR-025)

**Revisit:** Release 3; Q-006 decides whether the annotation loop is in release 3 or later.

#### OUT-002

**Summary:** Reconciling a claim mismatch; the checkpoint reports the mismatch and links the board's claim record, and the board's own process reconciles it

**Revisit:** If Q-007 puts claim reconciliation in scope.

#### OUT-003

**Summary:** Running a workflow definition (factory) or adopting a workflow-spec adapter; a checkpoint may carry an optional reference to a workflow stage

**Revisit:** When a second consumer needs a workflow definition read by the product.

#### OUT-004

**Summary:** Keeping tracker edits to the Resume here section for trackers other than GitHub Issues

**Revisit:** When Q-011 confirms which of Jira, Azure DevOps and Linear can round-trip a section of ticket text.

<!-- /prd-forge:details -->
