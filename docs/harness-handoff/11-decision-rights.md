---
id: harness-handoff-decision-rights
kind: decision-rights
schema: prd-forge/decision-rights@1
title: Decision rights and trust rules
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 10
order: 110
score: 88
blocking: 0
graded: 2026-12-12
decisions:
  - id: TR-001
    decision: Choose the one next action or blocker to record in the checkpoint
    stages: [ST-001]
    approver: PER-002
    delegable_to_agent: true
    never_delegated: false
    agent_role: acts-person-may-reverse
    evidence_required: >-
      The work done, the checks run with their revisions and results, and the claim and gate records.
    escalation: >-
      If the holding worker's session ends before it records one, the coordinator records 'no checkpoint' and assigns a worker to reconstruct it; the sponsor is told.
    acceptance:
      - >-
        Given a checkpoint with two next actions, when it is recorded, then it is refused.
      - >-
        Given the sponsor disagrees with a recorded next action, when they edit it, then the edit replaces it and the change is recorded with the sponsor's name.
    reversal: >-
      The sponsor or the coordinator sees the next action on the ticket and may replace it; the replacement is recorded in the ticket's history with who and when.
  - id: TR-002
    decision: >-
      Choose which text stands when the Resume here section changed in both the tracker and the shared record
    stages: [ST-002]
    approver: PER-002
    delegable_to_agent: true
    never_delegated: false
    agent_role: acts-person-may-reverse
    evidence_required: >-
      Both texts, their authors and times, and which one, if either, the sponsor wrote.
    escalation: >-
      If the holding worker's session ends first, the conflict stays open and the ticket shows it; nothing is chosen by order. A text the sponsor wrote stands unless the sponsor agrees.
    acceptance:
      - >-
        Given a conflict, when no one has chosen, then both texts remain visible and neither is applied.
      - >-
        Given one text is the sponsor's, when the holding worker tries to make its own text stand, then it is refused and the sponsor's text stays with the worker's as a note.
      - >-
        Given the holding worker chose one text, when the sponsor chooses the other, then the sponsor's choice applies and both choices are recorded.
    reversal: >-
      The sponsor and the coordinator see the choice in the sync report and the ticket's history and may reverse it; the reversal is recorded.
  - id: TR-003
    decision: Correct the Resume here section in the tracker
    stages: [ST-003]
    approver: PER-006
    delegable_to_agent: false
    never_delegated: false
    agent_role: none
    evidence_required: The current section as shown in the tracker.
    escalation: >-
      None needed: any reader with tracker access may correct; a conflict follows TR-002.
    acceptance:
      - >-
        Given a reader's correction and no local change, when the next sync runs, then the correction is kept.
      - >-
        Given the reader corrected the section and a worker also changed it since the last sync, when the next sync runs, then both texts stay visible and neither is applied (TR-002).
  - id: TR-004
    decision: Start new work although the baseline smoke check is red
    stages: [ST-004]
    approver: PER-003
    delegable_to_agent: false
    never_delegated: true
    agent_role: none
    evidence_required: The failing check, the baseline revision, and why the work cannot wait.
    escalation: >-
      Without the sponsor's recorded decision, no new work starts; the ticket shows blocked. If the sponsor is unavailable, it waits.
    acceptance:
      - >-
        Given a red baseline, when a worker tries to start new work, then it is refused unless the sponsor's decision is recorded on the ticket.
  - id: TR-005
    decision: Treat a verdict or approval of one revision as covering a later revision
    stages: [ST-005]
    approver: PER-003
    delegable_to_agent: false
    never_delegated: true
    agent_role: none
    evidence_required: >-
      The later revision, its differences from the approved one, and evidence that ran on it.
    escalation: >-
      Without the sponsor's recorded decision or a new verdict on the later revision, the verdict covers only the earlier one. If no reviewer is available, the coordinator routes the request and the ticket waits.
    acceptance:
      - >-
        Given a verdict on 8996527e and a current revision a41c0d2, when anyone reads the ticket, then it shows a41c0d2 as not reviewed until a verdict on a41c0d2 is recorded.
      - >-
        Given a reviewer agent marks its verdict on 8996527e as covering a41c0d2, when it records it, then it is refused: only the sponsor may extend a verdict.
  - id: TR-006
    decision: Reconcile a claim mismatch
    stages: [ST-005]
    approver: PER-003
    delegable_to_agent: false
    never_delegated: true
    agent_role: none
    evidence_required: >-
      Both identities: the holder the claim record names and the resuming worker; the claim record's link.
    escalation: >-
      Until the sponsor reconciles the claim through the board's claim process, the resuming worker stops and records the blocker. If the sponsor is unavailable, the ticket stays blocked.
    acceptance:
      - >-
        Given a claim mismatch, when the resuming worker reads the ticket, then the next action is not permitted until the claim record matches.
      - >-
        Given a worker agent asks the product to change the claim to itself, when it does, then the product refuses and points to the board's claim process and the sponsor.
  - id: TR-007
    decision: Take the next permitted action
    stages: [ST-006]
    approver: PER-001
    delegable_to_agent: true
    never_delegated: false
    agent_role: acts-person-may-reverse
    evidence_required: >-
      The conditions of a next permitted action: a green baseline, current evidence for what the action relies on, every prerequisite done, no pending gate, and a matching claim.
    escalation: >-
      If any of these is missing, the resuming worker records the blocker instead (FR-012). If the resuming worker is unavailable, the ticket stays as it is and the coordinator assigns another worker; nobody else takes the action in its name.
    acceptance:
      - >-
        Given all conditions met, when the resuming worker acts, then it records a new checkpoint for the new revision.
      - >-
        Given the coordinator disagrees with the action taken, when it reverses it, then the reversal is recorded with who and why.
    reversal: >-
      The coordinator and the sponsor see the action in the ticket's history and may reverse it; the reversal is recorded.
  - id: TR-008
    decision: Decide which worker takes which subtask
    stages: [ST-007]
    approver: PER-004
    delegable_to_agent: true
    never_delegated: false
    agent_role: acts-person-may-reverse
    evidence_required: >-
      The subtasks, each one's acceptance criteria, and each available worker's current claims.
    escalation: >-
      If the coordinator is unavailable, subtasks stay unassigned; the sponsor may assign.
    acceptance:
      - >-
        Given four subtasks, when the coordinator assigns them, then each shows its holder.
      - >-
        Given the sponsor reassigns one, when they do, then the reassignment is recorded.
    reversal: >-
      The sponsor sees each assignment and may reassign; the reassignment is recorded.
  - id: TR-009
    decision: Decide what to change in an item the worker holds
    stages: [ST-008]
    approver: PER-002
    delegable_to_agent: true
    never_delegated: false
    agent_role: acts-person-may-reverse
    evidence_required: >-
      The item's current state, its holder, and the change the worker intends, with the worker's reason.
    escalation: >-
      Changes to items a worker does not hold go to the coordinator. If the coordinator is unavailable, the change waits. If the coordinator disagrees with a change, it reverses it and tells the worker; the sponsor settles a dispute.
    acceptance:
      - >-
        Given a worker changes an item it holds, when the work is combined, then the change is recorded with the worker's name.
      - >-
        Given a worker changes an item it does not hold, when it records the change, then it is refused and the coordinator is asked.
    reversal: >-
      The sponsor sees every change and every reversal in the sync report and may reverse a change; the reversal is recorded with who and why.
  - id: TR-010
    decision: Choose the value in a same-field conflict
    stages: [ST-009]
    approver: PER-004
    delegable_to_agent: true
    never_delegated: false
    agent_role: proposes
    evidence_required: >-
      Both values, their authors and when each was made, plus the agent's reasons for the value it proposes and the limits of what it could see.
    escalation: >-
      If the coordinator is unavailable, the conflict stays open; nothing is chosen by combine order. The sponsor may decide.
    acceptance:
      - Given an open conflict, when no one has chosen, then neither value is applied.
      - >-
        Given the coordinator chose a value, when the sponsor overrides it, then the override applies and is recorded.
    reversal: >-
      The agent proposes a value with a reason; the coordinator accepts it; the sponsor may override, and the override is recorded.
  - id: TR-011
    decision: Repair a duplicate tracker ticket
    stages: [ST-010]
    approver: PER-004
    delegable_to_agent: true
    never_delegated: false
    agent_role: proposes
    evidence_required: >-
      Both tickets, their contents, which one the item is linked to, the agent's reasons for the survivor it proposes, and the limits of what it could see.
    escalation: >-
      If the coordinator is unavailable, both tickets stay and the report keeps listing them.
    acceptance:
      - >-
        Given a reported duplicate, when the coordinator collapses it, then one ticket remains and the sync report records the collapse for the sponsor to see.
      - >-
        Given an agent proposes a survivor, when it collapses the duplicate without the coordinator's confirmation, then it is refused and both tickets stay.
    reversal: >-
      The agent proposes the survivor with its reasons; the coordinator confirms; the sponsor sees the collapse in the sync report and may reopen the closed duplicate. The reversal is recorded.
  - id: TR-012
    decision: "Accept a subtask's evidence for its revision"
    stages: [ST-011]
    approver: PER-005
    delegable_to_agent: true
    never_delegated: false
    agent_role: acts-person-may-reverse
    evidence_required: The revision under review and the evidence that ran on it.
    escalation: >-
      If the reviewer is unavailable, the coordinator routes the request to another reviewer who did not write the work.
    acceptance:
      - >-
        Given stale evidence only, when the reviewer is asked for a verdict, then the verdict cannot be recorded as accepting that revision.
      - >-
        Given the reviewer wrote the work under review, when it records a verdict, then it is refused (C-002).
    reversal: >-
      The sponsor sees each verdict with its revision in the readiness view and may set it aside; the set-aside is recorded with who and why.
  - id: TR-013
    decision: Approve closing a parent ticket
    stages: [ST-012]
    approver: PER-003
    delegable_to_agent: false
    never_delegated: true
    agent_role: none
    evidence_required: >-
      Each subtask's state, its verdict and the revision it covers, and whether its evidence is current.
    escalation: Without the sponsor, the parent stays open.
    acceptance:
      - Given an open subtask, when closing is requested, then the close is refused.
      - >-
        Given all subtasks done on current evidence, when the sponsor approves, then the parent closes with the sponsor's name and date.
      - >-
        Given a coordinator agent tries to approve a parent close, when it does, then it is refused: only the sponsor approves.
  - id: TR-014
    decision: Decide what to steer after reading recent activity
    stages: [ST-013, ST-018]
    approver: PER-003
    delegable_to_agent: false
    never_delegated: false
    agent_role: none
    evidence_required: >-
      Recent activity for the window: handoffs, status and priority changes, and blockers, each with its ticket.
    escalation: "None: steering is the sponsor's own judgment."
    acceptance:
      - >-
        Given the recent activity view, when the sponsor comments on a ticket, then the comment appears on that ticket.
      - >-
        Given an agent records a steering decision, when it does, then it is refused: steering is the sponsor's judgment.
  - id: TR-015
    decision: Leave an annotation on a wiki snapshot
    stages: [ST-014]
    approver: PER-006
    delegable_to_agent: false
    never_delegated: false
    agent_role: none
    evidence_required: >-
      The snapshot's version, revision and date, and the paragraph being annotated.
    escalation: >-
      If the snapshot has been replaced, the reader is pointed to the newer one and may annotate that instead.
    acceptance:
      - >-
        Given a note added, when it is saved, then it is acknowledged with an identifier.
  - id: TR-016
    decision: Propose how to answer each annotation
    stages: [ST-015]
    approver: PER-004
    delegable_to_agent: true
    never_delegated: false
    agent_role: proposes
    evidence_required: >-
      The open annotations, the source document, the agent's reasons for each proposed part, and the limits of what it could see.
    escalation: If the coordinator is unavailable, annotations stay open and visible.
    acceptance:
      - >-
        Given 2 open annotations, when the coordinator proposes changes, then each part names its annotation.
      - >-
        Given the sponsor rejects a proposal, when they do, then the annotation stays open.
    reversal: >-
      The sponsor sees each part of the proposal with the annotation it answers and accepts or declines it (TR-017); a declined part leaves its annotation open, and the decline is recorded with the reason.
  - id: TR-017
    decision: Accept or decline each answer to an annotation
    stages: [ST-016]
    approver: PER-003
    delegable_to_agent: false
    never_delegated: true
    agent_role: none
    evidence_required: >-
      The annotation, the proposed change, and the source document's current revision.
    escalation: Without the sponsor, the proposed change waits and the annotations stay open.
    acceptance:
      - Given a decline with no reason, when it is recorded, then it is refused.
      - >-
        Given an agent accepts or declines an annotation's answer, when it records that, then it is refused: only the sponsor decides.
  - id: TR-018
    decision: Decide that a release is meaningful enough to republish the wiki snapshot
    stages: [ST-017]
    approver: PER-003
    delegable_to_agent: false
    never_delegated: true
    agent_role: none
    evidence_required: The release, its changes since the last snapshot, and the open annotations.
    escalation: "Without the sponsor's decision, the previous snapshot stays."
    acceptance:
      - >-
        Given a routine patch release, when no republish is decided, then the previous snapshot remains and shows its own version and date.
      - >-
        Given an agent decides a release is meaningful enough to republish, when it records that, then it is refused: only the sponsor decides, and the previous snapshot stays.
  - id: TR-019
    decision: Sync the checkpoint now, or hold it until a reported conflict is resolved
    stages: [ST-002]
    approver: PER-002
    delegable_to_agent: true
    never_delegated: false
    agent_role: acts-person-may-reverse
    evidence_required: >-
      The dry-run sync report: the fields it would replace and any open conflict.
    escalation: >-
      If the holding worker's session ends with the checkpoint unsynced, the coordinator sees it on the next sync report and syncs or asks the sponsor.
    acceptance:
      - >-
        Given an open conflict on the Resume here section, when the holding worker syncs, then the section is not overwritten and the conflict stays open.
      - >-
        Given no conflict, when the holding worker syncs, then the tracker shows the checkpoint and the report lists what changed.
    reversal: >-
      The coordinator and the sponsor see every sync in its report and may restore the previous text; the restore is recorded.
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-constraints, kind: constraints, path: ./10-constraints.md, title: "Constraints" }
  next: { id: harness-handoff-assumptions-risks-dependencies, kind: assumptions-risks-dependencies, path: ./12-assumptions-risks-dependencies.md, title: "Assumptions, risks and dependencies" }
  related:
    - { id: harness-handoff-journeys, kind: journeys, path: ./05-user-journeys.md, title: "User journeys" }
    - { id: harness-handoff-personas, kind: personas, path: ./04-personas.md, title: "Users and personas" }
---

# Decision rights and trust rules

19 decisions, one or more per journey stage. 6 are never delegated: each belongs to the sponsor, a person, and an agent that attempts one is refused.

| ID | Decision | Approver | Never delegated |
| --- | --- | --- | --- |
| TR-001 | Choose the one next action or blocker to record in the checkpoint | PER-002 HoldingWorker | no |
| TR-002 | Choose which text stands when the Resume here section changed in both the tracker and the shared record | PER-002 HoldingWorker | no |
| TR-003 | Correct the Resume here section in the tracker | PER-006 TrackerReader | no |
| TR-004 | Start new work although the baseline smoke check is red | PER-003 Sponsor | yes |
| TR-005 | Treat a verdict or approval of one revision as covering a later revision | PER-003 Sponsor | yes |
| TR-006 | Reconcile a claim mismatch | PER-003 Sponsor | yes |
| TR-007 | Take the next permitted action | PER-001 ResumingWorker | no |
| TR-008 | Decide which worker takes which subtask | PER-004 Coordinator | no |
| TR-009 | Decide what to change in an item the worker holds | PER-002 HoldingWorker | no |
| TR-010 | Choose the value in a same-field conflict | PER-004 Coordinator | no |
| TR-011 | Repair a duplicate tracker ticket | PER-004 Coordinator | no |
| TR-012 | Accept a subtask's evidence for its revision | PER-005 Reviewer | no |
| TR-013 | Approve closing a parent ticket | PER-003 Sponsor | yes |
| TR-014 | Decide what to steer after reading recent activity | PER-003 Sponsor | no |
| TR-015 | Leave an annotation on a wiki snapshot | PER-006 TrackerReader | no |
| TR-016 | Propose how to answer each annotation | PER-004 Coordinator | no |
| TR-017 | Accept or decline each answer to an annotation | PER-003 Sponsor | yes |
| TR-018 | Decide that a release is meaningful enough to republish the wiki snapshot | PER-003 Sponsor | yes |
| TR-019 | Sync the checkpoint now, or hold it until a reported conflict is resolved | PER-002 HoldingWorker | no |

## TR-001 — Choose the one next action or blocker to record in the checkpoint

HoldingWorker approves. Escalation: If the holding worker's session ends before it records one, the coordinator records 'no checkpoint' and assigns a worker to reconstruct it; the sponsor is told.

## TR-002 — Choose which text stands when the Resume here section changed in both the tracker and the shared record

HoldingWorker approves. Escalation: If the holding worker's session ends first, the conflict stays open and the ticket shows it; nothing is chosen by order. A text the sponsor wrote stands unless the sponsor agrees.

## TR-003 — Correct the Resume here section in the tracker

TrackerReader approves. Escalation: None needed: any reader with tracker access may correct; a conflict follows TR-002.

## TR-004 — Start new work although the baseline smoke check is red

Sponsor approves. Escalation: Without the sponsor's recorded decision, no new work starts; the ticket shows blocked. If the sponsor is unavailable, it waits.

## TR-005 — Treat a verdict or approval of one revision as covering a later revision

Sponsor approves. Escalation: Without the sponsor's recorded decision or a new verdict on the later revision, the verdict covers only the earlier one. If no reviewer is available, the coordinator routes the request and the ticket waits.

## TR-006 — Reconcile a claim mismatch

Sponsor approves. Escalation: Until the sponsor reconciles the claim through the board's claim process, the resuming worker stops and records the blocker. If the sponsor is unavailable, the ticket stays blocked.

## TR-007 — Take the next permitted action

ResumingWorker approves. Escalation: If any of these is missing, the resuming worker records the blocker instead (FR-012).

## TR-008 — Decide which worker takes which subtask

Coordinator approves. Escalation: If the coordinator is unavailable, subtasks stay unassigned; the sponsor may assign.

## TR-009 — Decide what to change in an item the worker holds

HoldingWorker approves. Escalation: Changes to items a worker does not hold go to the coordinator. If the coordinator disagrees with a change, it reverses it and tells the worker; the sponsor settles a dispute.

## TR-010 — Choose the value in a same-field conflict

Coordinator approves. Escalation: If the coordinator is unavailable, the conflict stays open; nothing is chosen by merge order. The sponsor may decide.

## TR-011 — Repair a duplicate tracker ticket

Coordinator approves. Escalation: If the coordinator is unavailable, both tickets stay and the report keeps listing them.

## TR-012 — Accept a subtask's evidence for its revision

Reviewer approves. Escalation: If the reviewer is unavailable, the coordinator routes the request to another reviewer who did not write the work.

## TR-013 — Approve closing a parent ticket

Sponsor approves. Escalation: Without the sponsor, the parent stays open.

## TR-014 — Decide what to steer after reading recent activity

Sponsor approves. Escalation: None: steering is the sponsor's own judgment.

## TR-015 — Leave an annotation on a wiki snapshot

TrackerReader approves. Escalation: If the snapshot has been replaced, the reader is pointed to the newer one and may annotate that instead.

## TR-016 — Propose how to answer each annotation

Coordinator approves. Escalation: If the coordinator is unavailable, annotations stay open and visible.

## TR-017 — Accept or decline each answer to an annotation

Sponsor approves. Escalation: Without the sponsor, the proposed change waits and the annotations stay open.

## TR-018 — Decide that a release is meaningful enough to republish the wiki snapshot

Sponsor approves. Escalation: Without the sponsor's decision, the previous snapshot stays.

## TR-019 — Sync the checkpoint now, or hold it until a reported conflict is resolved

HoldingWorker approves. Escalation: If the holding worker's session ends with the checkpoint unsynced, the coordinator sees it on the next sync report and syncs or asks the sponsor.

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### TR-001

**Decision:** Choose the one next action or blocker to record in the checkpoint

**Stages:** ST-001

**Approver:** PER-002

**Delegable to an agent:** yes

**Never delegated:** no

**Agent role:** acts-person-may-reverse

**Evidence required:** The work done, the checks run with their revisions and results, and the claim and gate records.

**Escalation:** If the holding worker's session ends before it records one, the coordinator records 'no checkpoint' and assigns a worker to reconstruct it; the sponsor is told.

**Acceptance:**

1. Given a checkpoint with two next actions, when it is recorded, then it is refused.
2. Given the sponsor disagrees with a recorded next action, when they edit it, then the edit replaces it and the change is recorded with the sponsor's name.

**Reversal:** The sponsor or the coordinator sees the next action on the ticket and may replace it; the replacement is recorded in the ticket's history with who and when.

### TR-002

**Decision:** Choose which text stands when the Resume here section changed in both the tracker and the shared record

**Stages:** ST-002

**Approver:** PER-002

**Delegable to an agent:** yes

**Never delegated:** no

**Agent role:** acts-person-may-reverse

**Evidence required:** Both texts, their authors and times, and which one, if either, the sponsor wrote.

**Escalation:** If the holding worker's session ends first, the conflict stays open and the ticket shows it; nothing is chosen by order. A text the sponsor wrote stands unless the sponsor agrees.

**Acceptance:**

1. Given a conflict, when no one has chosen, then both texts remain visible and neither is applied.
2. Given one text is the sponsor's, when the holding worker tries to make its own text stand, then it is refused and the sponsor's text stays with the worker's as a note.
3. Given the holding worker chose one text, when the sponsor chooses the other, then the sponsor's choice applies and both choices are recorded.

**Reversal:** The sponsor and the coordinator see the choice in the sync report and the ticket's history and may reverse it; the reversal is recorded.

### TR-003

**Decision:** Correct the Resume here section in the tracker

**Stages:** ST-003

**Approver:** PER-006

**Delegable to an agent:** no

**Never delegated:** no

**Agent role:** none

**Evidence required:** The current section as shown in the tracker.

**Escalation:** None needed: any reader with tracker access may correct; a conflict follows TR-002.

**Acceptance:**

1. Given a reader's correction and no local change, when the next sync runs, then the correction is kept.
2. Given the reader corrected the section and a worker also changed it since the last sync, when the next sync runs, then both texts stay visible and neither is applied (TR-002).

### TR-004

**Decision:** Start new work although the baseline smoke check is red

**Stages:** ST-004

**Approver:** PER-003

**Delegable to an agent:** no

**Never delegated:** yes

**Agent role:** none

**Evidence required:** The failing check, the baseline revision, and why the work cannot wait.

**Escalation:** Without the sponsor's recorded decision, no new work starts; the ticket shows blocked. If the sponsor is unavailable, it waits.

**Acceptance:**

1. Given a red baseline, when a worker tries to start new work, then it is refused unless the sponsor's decision is recorded on the ticket.

### TR-005

**Decision:** Treat a verdict or approval of one revision as covering a later revision

**Stages:** ST-005

**Approver:** PER-003

**Delegable to an agent:** no

**Never delegated:** yes

**Agent role:** none

**Evidence required:** The later revision, its differences from the approved one, and evidence that ran on it.

**Escalation:** Without the sponsor's recorded decision or a new verdict on the later revision, the verdict covers only the earlier one. If no reviewer is available, the coordinator routes the request and the ticket waits.

**Acceptance:**

1. Given a verdict on 8996527e and a current revision a41c0d2, when anyone reads the ticket, then it shows a41c0d2 as not reviewed until a verdict on a41c0d2 is recorded.
2. Given a reviewer agent marks its verdict on 8996527e as covering a41c0d2, when it records it, then it is refused: only the sponsor may extend a verdict.

### TR-006

**Decision:** Reconcile a claim mismatch

**Stages:** ST-005

**Approver:** PER-003

**Delegable to an agent:** no

**Never delegated:** yes

**Agent role:** none

**Evidence required:** Both identities: the holder the claim record names and the resuming worker; the claim record's link.

**Escalation:** Until the sponsor reconciles the claim through the board's claim process, the resuming worker stops and records the blocker. If the sponsor is unavailable, the ticket stays blocked.

**Acceptance:**

1. Given a claim mismatch, when the resuming worker reads the ticket, then the next action is not permitted until the claim record matches.
2. Given a worker agent asks the product to change the claim to itself, when it does, then the product refuses and points to the board's claim process and the sponsor.

### TR-007

**Decision:** Take the next permitted action

**Stages:** ST-006

**Approver:** PER-001

**Delegable to an agent:** yes

**Never delegated:** no

**Agent role:** acts-person-may-reverse

**Evidence required:** The conditions of a next permitted action: a green baseline, current evidence for what the action relies on, every prerequisite done, no pending gate, and a matching claim.

**Escalation:** If any of these is missing, the resuming worker records the blocker instead (FR-012). If the resuming worker is unavailable, the ticket stays as it is and the coordinator assigns another worker; nobody else takes the action in its name.

**Acceptance:**

1. Given all conditions met, when the resuming worker acts, then it records a new checkpoint for the new revision.
2. Given the coordinator disagrees with the action taken, when it reverses it, then the reversal is recorded with who and why.

**Reversal:** The coordinator and the sponsor see the action in the ticket's history and may reverse it; the reversal is recorded.

### TR-008

**Decision:** Decide which worker takes which subtask

**Stages:** ST-007

**Approver:** PER-004

**Delegable to an agent:** yes

**Never delegated:** no

**Agent role:** acts-person-may-reverse

**Evidence required:** The subtasks, each one's acceptance criteria, and each available worker's current claims.

**Escalation:** If the coordinator is unavailable, subtasks stay unassigned; the sponsor may assign.

**Acceptance:**

1. Given four subtasks, when the coordinator assigns them, then each shows its holder.
2. Given the sponsor reassigns one, when they do, then the reassignment is recorded.

**Reversal:** The sponsor sees each assignment and may reassign; the reassignment is recorded.

### TR-009

**Decision:** Decide what to change in an item the worker holds

**Stages:** ST-008

**Approver:** PER-002

**Delegable to an agent:** yes

**Never delegated:** no

**Agent role:** acts-person-may-reverse

**Evidence required:** The item's current state, its holder, and the change the worker intends, with the worker's reason.

**Escalation:** Changes to items a worker does not hold go to the coordinator. If the coordinator is unavailable, the change waits. If the coordinator disagrees with a change, it reverses it and tells the worker; the sponsor settles a dispute.

**Acceptance:**

1. Given a worker changes an item it holds, when the work is combined, then the change is recorded with the worker's name.
2. Given a worker changes an item it does not hold, when it records the change, then it is refused and the coordinator is asked.

**Reversal:** The sponsor sees every change and every reversal in the sync report and may reverse a change; the reversal is recorded with who and why.

### TR-010

**Decision:** Choose the value in a same-field conflict

**Stages:** ST-009

**Approver:** PER-004

**Delegable to an agent:** yes

**Never delegated:** no

**Agent role:** proposes

**Evidence required:** Both values, their authors and when each was made, plus the agent's reasons for the value it proposes and the limits of what it could see.

**Escalation:** If the coordinator is unavailable, the conflict stays open; nothing is chosen by combine order. The sponsor may decide.

**Acceptance:**

1. Given an open conflict, when no one has chosen, then neither value is applied.
2. Given the coordinator chose a value, when the sponsor overrides it, then the override applies and is recorded.

**Reversal:** The agent proposes a value with a reason; the coordinator accepts it; the sponsor may override, and the override is recorded.

### TR-011

**Decision:** Repair a duplicate tracker ticket

**Stages:** ST-010

**Approver:** PER-004

**Delegable to an agent:** yes

**Never delegated:** no

**Agent role:** proposes

**Evidence required:** Both tickets, their contents, which one the item is linked to, the agent's reasons for the survivor it proposes, and the limits of what it could see.

**Escalation:** If the coordinator is unavailable, both tickets stay and the report keeps listing them.

**Acceptance:**

1. Given a reported duplicate, when the coordinator collapses it, then one ticket remains and the sync report records the collapse for the sponsor to see.
2. Given an agent proposes a survivor, when it collapses the duplicate without the coordinator's confirmation, then it is refused and both tickets stay.

**Reversal:** The agent proposes the survivor with its reasons; the coordinator confirms; the sponsor sees the collapse in the sync report and may reopen the closed duplicate. The reversal is recorded.

### TR-012

**Decision:** Accept a subtask's evidence for its revision

**Stages:** ST-011

**Approver:** PER-005

**Delegable to an agent:** yes

**Never delegated:** no

**Agent role:** acts-person-may-reverse

**Evidence required:** The revision under review and the evidence that ran on it.

**Escalation:** If the reviewer is unavailable, the coordinator routes the request to another reviewer who did not write the work.

**Acceptance:**

1. Given stale evidence only, when the reviewer is asked for a verdict, then the verdict cannot be recorded as accepting that revision.
2. Given the reviewer wrote the work under review, when it records a verdict, then it is refused (C-002).

**Reversal:** The sponsor sees each verdict with its revision in the readiness view and may set it aside; the set-aside is recorded with who and why.

### TR-013

**Decision:** Approve closing a parent ticket

**Stages:** ST-012

**Approver:** PER-003

**Delegable to an agent:** no

**Never delegated:** yes

**Agent role:** none

**Evidence required:** Each subtask's state, its verdict and the revision it covers, and whether its evidence is current.

**Escalation:** Without the sponsor, the parent stays open.

**Acceptance:**

1. Given an open subtask, when closing is requested, then the close is refused.
2. Given all subtasks done on current evidence, when the sponsor approves, then the parent closes with the sponsor's name and date.
3. Given a coordinator agent tries to approve a parent close, when it does, then it is refused: only the sponsor approves.

### TR-014

**Decision:** Decide what to steer after reading recent activity

**Stages:** ST-013, ST-018

**Approver:** PER-003

**Delegable to an agent:** no

**Never delegated:** no

**Agent role:** none

**Evidence required:** Recent activity for the window: handoffs, status and priority changes, and blockers, each with its ticket.

**Escalation:** None: steering is the sponsor's own judgment.

**Acceptance:**

1. Given the recent activity view, when the sponsor comments on a ticket, then the comment appears on that ticket.
2. Given an agent records a steering decision, when it does, then it is refused: steering is the sponsor's judgment.

### TR-015

**Decision:** Leave an annotation on a wiki snapshot

**Stages:** ST-014

**Approver:** PER-006

**Delegable to an agent:** no

**Never delegated:** no

**Agent role:** none

**Evidence required:** The snapshot's version, revision and date, and the paragraph being annotated.

**Escalation:** If the snapshot has been replaced, the reader is pointed to the newer one and may annotate that instead.

**Acceptance:**

1. Given a note added, when it is saved, then it is acknowledged with an identifier.

### TR-016

**Decision:** Propose how to answer each annotation

**Stages:** ST-015

**Approver:** PER-004

**Delegable to an agent:** yes

**Never delegated:** no

**Agent role:** proposes

**Evidence required:** The open annotations, the source document, the agent's reasons for each proposed part, and the limits of what it could see.

**Escalation:** If the coordinator is unavailable, annotations stay open and visible.

**Acceptance:**

1. Given 2 open annotations, when the coordinator proposes changes, then each part names its annotation.
2. Given the sponsor rejects a proposal, when they do, then the annotation stays open.

**Reversal:** The sponsor sees each part of the proposal with the annotation it answers and accepts or declines it (TR-017); a declined part leaves its annotation open, and the decline is recorded with the reason.

### TR-017

**Decision:** Accept or decline each answer to an annotation

**Stages:** ST-016

**Approver:** PER-003

**Delegable to an agent:** no

**Never delegated:** yes

**Agent role:** none

**Evidence required:** The annotation, the proposed change, and the source document's current revision.

**Escalation:** Without the sponsor, the proposed change waits and the annotations stay open.

**Acceptance:**

1. Given a decline with no reason, when it is recorded, then it is refused.
2. Given an agent accepts or declines an annotation's answer, when it records that, then it is refused: only the sponsor decides.

### TR-018

**Decision:** Decide that a release is meaningful enough to republish the wiki snapshot

**Stages:** ST-017

**Approver:** PER-003

**Delegable to an agent:** no

**Never delegated:** yes

**Agent role:** none

**Evidence required:** The release, its changes since the last snapshot, and the open annotations.

**Escalation:** Without the sponsor's decision, the previous snapshot stays.

**Acceptance:**

1. Given a routine patch release, when no republish is decided, then the previous snapshot remains and shows its own version and date.
2. Given an agent decides a release is meaningful enough to republish, when it records that, then it is refused: only the sponsor decides, and the previous snapshot stays.

### TR-019

**Decision:** Sync the checkpoint now, or hold it until a reported conflict is resolved

**Stages:** ST-002

**Approver:** PER-002

**Delegable to an agent:** yes

**Never delegated:** no

**Agent role:** acts-person-may-reverse

**Evidence required:** The dry-run sync report: the fields it would replace and any open conflict.

**Escalation:** If the holding worker's session ends with the checkpoint unsynced, the coordinator sees it on the next sync report and syncs or asks the sponsor.

**Acceptance:**

1. Given an open conflict on the Resume here section, when the holding worker syncs, then the section is not overwritten and the conflict stays open.
2. Given no conflict, when the holding worker syncs, then the tracker shows the checkpoint and the report lists what changed.

**Reversal:** The coordinator and the sponsor see every sync in its report and may restore the previous text; the restore is recorded.

<!-- /prd-forge:details -->
