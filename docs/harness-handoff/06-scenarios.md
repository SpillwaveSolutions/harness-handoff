---
id: harness-handoff-scenarios
kind: scenarios
schema: prd-forge/scenarios@1
title: Scenarios
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 5
order: 60
score: 89
blocking: 0
graded: 2026-12-12
scenarios:
  - id: SC-001
    journey: J-001
    stage: ST-004
    stages: [ST-001, ST-002, ST-003, ST-004, ST-005, ST-006]
    persona: PER-001
    variant: happy
    priority: must
    situation: first-use
    shown_in: report
    lifecycles: [LC-001]
    wireframes: [WF-002]
    context: >-
      Book Harness ticket, Board #270. The holding worker recorded: artifact Book Harness PR 5 at revision 8996527e; smoke check passed at that revision; next action: route the offline review to grok-build/worker1_elon; claim held by codex/worker2_sam.
    trigger: codex/worker2_sam is handed the ticket in a fresh session, with no transcript.
    course:
      - They read the Resume here section
      - They re-run the smoke check at 8996527e and see it pass
      - They see the review evidence marked current for 8996527e
      - They see that they hold the claim
      - They route the review to grok-build/worker1_elon and record a new checkpoint
    expected_outcome: >-
      The review request names the full link to Book Harness PR 5 and revision 8996527e, and the ticket shows a new checkpoint whose next action is 'await Elon's verdict'.
  - id: SC-002
    journey: J-001
    stage: ST-005
    persona: PER-001
    variant: exception
    priority: must
    situation: return
    shown_in: report
    branches_from:
      scenario: SC-001
      step: 4
    rejoins: ST-006
    lifecycles: [LC-001]
    wireframes: [WF-002]
    context: >-
      As SC-001, except the claim is held under codex/worker__bh-270_08_12_2026 (Quinn) while the resuming worker is codex/worker2_sam (Sam).
    trigger: Sam resumes the ticket.
    course:
      - They read the checkpoint
      - >-
        They see 'claim mismatch: held by codex/worker__bh-270_08_12_2026' with a link to the board's claim record
      - They do not route the review
      - >-
        They record the blocker 'reconcile the claim through the board process' and who can clear it
    expected_outcome: >-
      No review is routed; the ticket shows status blocked, the blocker text, and the link to the claim record; nothing was escalated to the sponsor as a decision.
  - id: SC-003
    journey: J-001
    stage: ST-004
    persona: PER-001
    variant: exception
    priority: must
    situation: return
    shown_in: report
    branches_from:
      scenario: SC-001
      step: 2
    lifecycles: [LC-001]
    wireframes: [WF-009]
    context: >-
      A ticket whose checkpoint names baseline revision 3f2a91c and the smoke check 'run the four fixture suites'. Since then a dependency changed and the check now fails.
    trigger: A fresh worker resumes the ticket.
    course:
      - They re-run the smoke check at 3f2a91c
      - "They see 'baseline red' and the failing check"
      - "They record the blocker 'baseline red at 3f2a91c'"
    expected_outcome: >-
      No new feature work is started; the ticket shows blocked with 'baseline red at 3f2a91c' and the failing check named.
  - id: SC-004
    journey: J-001
    stage: ST-005
    persona: PER-001
    variant: exception
    priority: must
    situation: return
    shown_in: report
    branches_from:
      scenario: SC-001
      step: 3
    lifecycles: [LC-001]
    wireframes: [WF-002]
    context: >-
      Book Harness PR 5 received a passing verdict from grok-build/worker1_elon at 8996527e. A later push moved the PR to revision a41c0d2; the workflow stage is unchanged and the smoke check passes.
    trigger: A fresh worker resumes the ticket.
    course:
      - They see the smoke check pass at the baseline
      - "They see the verdict marked 'covers 8996527e, not a41c0d2'"
      - "They record the next action 'request review of a41c0d2'"
    expected_outcome: >-
      The ticket does not show the PR as reviewed at a41c0d2; the next action is a review request for a41c0d2, and no merge or release was attempted.
  - id: SC-005
    journey: J-001
    stage: ST-002
    stages: [ST-002, ST-003]
    persona: PER-002
    variant: alternate
    priority: must
    situation: concurrent
    shown_in: report
    lifecycles: [LC-001]
    wireframes: [WF-003]
    context: >-
      The sponsor edited the next action in the tracker to 'hold until Rick decides Q-003' at 09:10; at 09:40 the holding worker recorded a new next action locally.
    trigger: "The holding worker syncs at 09:45."
    course:
      - They see a conflict on the Resume here section
      - They see both texts, who wrote each, and when
      - >-
        They keep the sponsor's text, add their own as a note, and give the reason
    expected_outcome: >-
      Neither text is lost: the tracker and the shared record both show the sponsor's next action with the worker's text as a note, and the sync report lists the conflict, who resolved it and why.
  - id: SC-006
    journey: J-002
    stage: ST-009
    stages: [ST-008, ST-009]
    persona: PER-004
    variant: happy
    priority: should
    situation: concurrent
    shown_in: report
    wireframes: [WF-004]
    context: >-
      A parent ticket with four subtasks held by four workers; worker 1 changes the parent's priority to P1, worker 2 changes its title, workers 3 and 4 change only their subtasks.
    trigger: The coordinator combines the four workers' changes.
    course:
      - "They combine the four subtasks' work in one order"
      - They see no conflict
      - They read that every field change from all four subtasks is present
    expected_outcome: >-
      In whichever of the 24 orders the work is combined, the parent shows priority P1 and the new title, every subtask change is present, and no conflict is shown.
  - id: SC-007
    journey: J-002
    stage: ST-009
    persona: PER-004
    variant: exception
    priority: should
    situation: concurrent
    shown_in: report
    branches_from:
      scenario: SC-006
      step: 2
    lifecycles: [LC-002]
    wireframes: [WF-004]
    context: >-
      Workers 1 and 2 both retitle the parent: 'Ship resume check' and 'Ship cold-start fixture'.
    trigger: The coordinator combines the workers' changes.
    course:
      - "They see one conflict on the parent's title"
      - They see both titles, their authors and when each was made
      - "They choose 'Ship resume check' and record why"
    expected_outcome: >-
      The parent's title is the chosen one, the conflict shows resolved by the coordinator with the reason, and in no combine order was either title applied without the conflict.
  - id: SC-008
    journey: J-002
    stage: ST-010
    persona: PER-004
    variant: exception
    priority: should
    situation: concurrent
    shown_in: report
    branches_from:
      scenario: SC-006
      step: 1
    wireframes: [WF-011]
    context: >-
      Two sync runs run within 3 seconds of each other for a new subtask with no ticket yet; the tracker's search lags 5 seconds.
    trigger: Both sync runs create a ticket.
    course:
      - "They read the second run's sync report"
      - They see both tickets named, with their links
      - They see the earlier ticket proposed as the survivor
    expected_outcome: >-
      The same run's sync report names both tickets for the subtask, with their links and the proposed survivor; repairing it is the coordinator's next decision (TR-011).
  - id: SC-009
    journey: J-002
    stage: ST-012
    stages: [ST-011, ST-012]
    persona: PER-003
    variant: exception
    priority: should
    situation: return
    shown_in: report
    wireframes: [WF-005]
    context: >-
      A parent with four subtasks; three are done with verdicts, one is still in progress.
    trigger: >-
      The coordinator asks the sponsor to close parent 'Ship resume check' while subtask 4 is in progress.
    course:
      - They read the readiness view
      - They see subtask 4 named as in progress
      - They see the close refused
    expected_outcome: The parent stays open, and the refusal names the open subtask.
  - id: SC-010
    journey: J-001
    stage: ST-004
    stages: [ST-004, ST-005]
    persona: PER-001
    variant: alternate
    priority: must
    situation: return
    shown_in: report
    lifecycles: [LC-001]
    wireframes: [WF-002]
    context: >-
      A ticket checkpointed 20 days ago; since then the work log was compacted every night and the ticket's prerequisite, closed 18 days ago, moved to the archive.
    trigger: A fresh worker resumes the ticket.
    course:
      - They read the checkpoint, unchanged by the compactions
      - They see the archived prerequisite listed as done
      - They see the next action shown as dependency-ready
    expected_outcome: >-
      The checkpoint and the prerequisite's done status are both present, and the next action is shown as dependency-ready.
  - id: SC-011
    journey: J-004
    stage: ST-017
    persona: PER-003
    variant: happy
    priority: should
    situation: return
    shown_in: report
    wireframes: [WF-007]
    context: >-
      Release 0.2.0's design snapshot carries 3 annotations; the sponsor accepted 1, declined 1 with a reason, and left 1 open.
    trigger: The coordinator republishes at the next meaningful release.
    course:
      - They open the new snapshot
      - They see its source version, revision and date
      - They see the open annotation, and the declined one with its reason
    expected_outcome: >-
      The new snapshot shows 1 open and 1 declined annotation, and the accepted change in the text.
  - id: SC-012
    journey: J-004
    stage: ST-017
    persona: PER-003
    variant: exception
    priority: should
    situation: return
    shown_in: report
    branches_from:
      scenario: SC-011
      step: 3
    wireframes: [WF-007]
    context: >-
      As SC-011, but the annotated paragraph was rewritten by the accepted change, so the open note no longer has its anchor.
    trigger: The coordinator republishes.
    course:
      - They open the new snapshot
      - "They see the annotation in a 'notes whose text moved' list"
      - They reattach it to the new paragraph or close it
    expected_outcome: >-
      The annotation is still visible after the republish, listed as moved, and not deleted.
  - id: SC-013
    journey: J-003
    stage: ST-013
    persona: PER-003
    variant: exception
    priority: should
    situation: first-use
    shown_in: report
    wireframes: [WF-008]
    context: A board with no handoffs in the last 14 days.
    trigger: The sponsor opens the recent activity view.
    course:
      - They ask for recent activity
      - >-
        They see 'no handoffs, status changes or blockers in the last 14 days'
    expected_outcome: >-
      The sponsor sees 'no handoffs, status changes or blockers in the last 14 days' and no other entries.
  - id: SC-014
    journey: J-001
    stage: ST-005
    persona: PER-001
    variant: alternate
    priority: must
    situation: first-use
    shown_in: report
    lifecycles: [LC-001]
    wireframes: [WF-002]
    context: >-
      Ticket 270 is in progress and its checkpoint state is none: no checkpoint has been recorded.
    trigger: A fresh worker opens the ticket.
    course:
      - They open the ticket with no transcript
      - They see the checkpoint state 'none'
      - They see no next action invented for them
    expected_outcome: >-
      The worker sees 'no checkpoint' and does not take an action the ticket did not record.
  - id: SC-015
    journey: J-001
    stage: ST-006
    stages: [ST-006, ST-003]
    persona: PER-002
    variant: happy
    priority: must
    situation: return
    shown_in: report
    lifecycles: [LC-001]
    wireframes: [WF-001]
    context: >-
      The holding worker has just taken the one permitted action on ticket 270. The checkpoint state is current.
    trigger: The worker closes the ticket.
    course:
      - They record the new checkpoint for the action they took
      - They close the ticket
      - They see the last checkpoint kept with the closed ticket
    expected_outcome: >-
      The ticket's checkpoint state is closed, and the last checkpoint is still readable on the closed ticket.
  - id: SC-016
    journey: J-004
    stage: ST-017
    persona: PER-004
    variant: exception
    priority: should
    situation: return
    shown_in: report
    branches_from:
      scenario: SC-011
      step: 1
    wireframes: [WF-007]
    context: >-
      As SC-011, but the sponsor has not named this release as meaningful.
    trigger: The coordinator is about to republish.
    course:
      - They see the open annotation still on the current snapshot
      - They see the republish refused
      - They see the reason 'wait for a release the sponsor names as meaningful'
    expected_outcome: >-
      The snapshot is not republished, and the open annotation stays on the current snapshot.
lifecycles:
  - id: LC-001
    subject: "a ticket's checkpoint"
    states:
      - name: none
        meaning: The ticket has no checkpoint yet.
      - name: current
        meaning: "The checkpoint names the ticket's current revision."
      - name: stale
        meaning: >-
          The ticket's revision moved on since the checkpoint was written.
      - name: in-conflict
        meaning: >-
          Two different texts were written for the Resume here section and neither has been chosen.
      - name: superseded
        meaning: >-
          A newer checkpoint replaced it; it stays in the ticket's history.
      - name: closed
        meaning: The ticket closed; the last checkpoint is kept with the closed ticket.
    initial: none
    final:
      - closed
      - superseded
    transitions:
      - from: none
        to: current
        when: The holding worker records a checkpoint
        rule: Only the claim holder records a next action (TR-001)
        by: PER-002
      - from: current
        to: stale
        when: A new revision of the artifact appears
        rule: Any revision change marks the checkpoint stale; nobody decides it
        by: "automatic: no one decides"
      - from: current
        to: superseded
        when: A worker records a new checkpoint after a permitted action
        rule: >-
          Only the claim holder records a next action; any worker may record a blocker (TR-007, FR-012)
        by: PER-001
      - from: current
        to: in-conflict
        when: The tracker text and the local text both changed since the last sync
        rule: A conflict is shown, never resolved by order (TR-002)
        by: PER-002
      - from: in-conflict
        to: current
        when: The holding worker chooses which text stands
        rule: >-
          A text the sponsor wrote stands unless the sponsor agrees; the sponsor may override (TR-002)
        by: PER-002
      - from: stale
        to: superseded
        when: The resuming worker records a new checkpoint
        rule: >-
          Only the claim holder records a next action; any worker may record a blocker (TR-007, FR-012)
        by: PER-001
      - from: current
        to: closed
        when: The ticket closes
        rule: >-
          The ticket closes by the board's close rule (FR-011). TR-013 is the sponsor's approval of a parent close and does not apply to this transition.
        by: PER-002
  - id: LC-002
    subject: a same-field conflict
    states:
      - name: open
        meaning: Two values for one field are shown and neither is applied.
      - name: resolved
        meaning: A person or the coordinator chose a value and recorded why.
      - name: overridden
        meaning: The sponsor replaced the chosen value.
    initial: open
    final:
      - resolved
      - overridden
    transitions:
      - from: open
        to: resolved
        when: The coordinator chooses a value
        rule: The choice records who and why (TR-010)
        by: PER-004
      - from: resolved
        to: overridden
        when: The sponsor disagrees
        rule: The sponsor may override any agent decision (TR-010)
        by: PER-003
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-journeys, kind: journeys, path: ./05-user-journeys.md, title: "User journeys" }
  next: { id: harness-handoff-scope, kind: scope, path: ./07-scope.md, title: "Scope" }
  related:
    - { id: harness-handoff-journeys, kind: journeys, path: ./05-user-journeys.md, title: "User journeys" }
    - { id: harness-handoff-functional-requirements, kind: functional-requirements, path: ./08-functional-requirements.md, title: "Functional requirements" }
---

# Scenarios

Thirteen scenarios with real values from the Book Harness case and the parallel-merge fixture, and two lifecycles: the checkpoint (LC-001) and a same-field conflict (LC-002).

| ID | Journey | Stage | Variant | Situation | Priority |
| --- | --- | --- | --- | --- | --- |
| SC-001 | J-001 | ST-004 | happy | first-use | must |
| SC-002 | J-001 | ST-005 | exception | return | must |
| SC-003 | J-001 | ST-004 | exception | return | must |
| SC-004 | J-001 | ST-005 | exception | return | must |
| SC-005 | J-001 | ST-002 | alternate | concurrent | must |
| SC-006 | J-002 | ST-009 | happy | concurrent | should |
| SC-007 | J-002 | ST-009 | exception | concurrent | should |
| SC-008 | J-002 | ST-010 | exception | concurrent | should |
| SC-009 | J-002 | ST-012 | exception | return | should |
| SC-010 | J-001 | ST-004 | alternate | return | must |
| SC-011 | J-003 | ST-017 | happy | return | should |
| SC-012 | J-003 | ST-017 | exception | return | should |
| SC-013 | J-003 | ST-013 | exception | first-use | should |

## SC-001 — codex/worker2_sam is handed the ticket in a fresh session, with no transcript.

The review request names the full link to Book Harness PR 5 and revision 8996527e, and the ticket shows a new checkpoint whose next action is 'await Elon's verdict'.

## SC-002 — Sam resumes the ticket.

No review is routed; the ticket shows status blocked, the blocker text, and the link to the claim record; nothing was escalated to the sponsor as a decision.

## SC-003 — A fresh worker resumes the ticket.

No new feature work is started; the ticket shows blocked with 'baseline red at 3f2a91c' and the failing check named.

## SC-004 — A fresh worker resumes the ticket.

The ticket does not show the PR as reviewed at a41c0d2; the next action is a review request for a41c0d2, and no merge or release was attempted.

## SC-005 — The holding worker syncs at 09:45.

Neither text is lost: the tracker and the shared record both show the sponsor's next action with the worker's text as a note, and the sync report lists the conflict, who resolved it and why.

## SC-006 — The coordinator combines the four workers' changes.

In whichever of the 24 orders the work is combined, the parent shows priority P1 and the new title, every subtask change is present, and no conflict is shown.

## SC-007 — The coordinator combines the workers' changes.

The parent's title is the chosen one, the conflict shows resolved by the coordinator with the reason, and in no combine order was either title applied without the conflict.

## SC-008 — Both sync runs create a ticket.

The same run's sync report names both tickets for the subtask, with their links and the proposed survivor; repairing it is the coordinator's next decision (TR-011).

## SC-009 — The coordinator asks the sponsor to close parent 'Ship resume check' while subtask 4 is in progress.

The parent stays open, and the refusal names the open subtask.

## SC-010 — A fresh worker resumes the ticket.

The checkpoint and the prerequisite's done status are both present, and the next action is shown as dependency-ready.

## SC-011 — The coordinator republishes at the next meaningful release.

The new snapshot shows 1 open and 1 declined annotation, and the accepted change in the text.

## SC-012 — The coordinator republishes.

The annotation is still visible after the republish, listed as moved, and not deleted.

## SC-013 — The sponsor opens the recent activity view.

The sponsor sees 'no handoffs, status changes or blockers in the last 14 days' and no other entries.

## LC-001 — Lifecycle of a ticket's checkpoint

States: none, current, stale, in-conflict, superseded, closed.

## LC-002 — Lifecycle of a same-field conflict

States: open, resolved, overridden.

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### Scenarios in detail

#### SC-001

**Context:** Book Harness ticket, Board #270. The holding worker recorded: artifact Book Harness PR 5 at revision 8996527e; smoke check passed at that revision; next action: route the offline review to grok-build/worker1_elon; claim held by codex/worker2_sam.

**Journey:** J-001

**Stage:** ST-004

**Stages:** ST-001, ST-002, ST-003, ST-004, ST-005, ST-006

**Persona:** PER-001

**Variant:** happy

**Priority:** must

**Situation:** first-use

**Shown in:** report

**Lifecycles:** LC-001

**Wireframes:** WF-002

**Trigger:** codex/worker2_sam is handed the ticket in a fresh session, with no transcript.

**Course:**

1. They read the Resume here section
2. They re-run the smoke check at 8996527e and see it pass
3. They see the review evidence marked current for 8996527e
4. They see that they hold the claim
5. They route the review to grok-build/worker1_elon and record a new checkpoint

**Expected outcome:** The review request names the full link to Book Harness PR 5 and revision 8996527e, and the ticket shows a new checkpoint whose next action is 'await Elon's verdict'.

#### SC-002

**Context:** As SC-001, except the claim is held under codex/worker__bh-270_08_12_2026 (Quinn) while the resuming worker is codex/worker2_sam (Sam).

**Journey:** J-001

**Stage:** ST-005

**Persona:** PER-001

**Variant:** exception

**Priority:** must

**Situation:** return

**Shown in:** report

**Lifecycles:** LC-001

**Wireframes:** WF-002

**Trigger:** Sam resumes the ticket.

**Course:**

1. They read the checkpoint
2. They see 'claim mismatch: held by codex/worker__bh-270_08_12_2026' with a link to the board's claim record
3. They do not route the review
4. They record the blocker 'reconcile the claim through the board process' and who can clear it

**Expected outcome:** No review is routed; the ticket shows status blocked, the blocker text, and the link to the claim record; nothing was escalated to the sponsor as a decision.

**Branches from:**

- **Scenario:** SC-001
- **Step:** 4

**Rejoins:** ST-006

#### SC-003

**Context:** A ticket whose checkpoint names baseline revision 3f2a91c and the smoke check 'run the four fixture suites'. Since then a dependency changed and the check now fails.

**Journey:** J-001

**Stage:** ST-004

**Persona:** PER-001

**Variant:** exception

**Priority:** must

**Situation:** return

**Shown in:** report

**Lifecycles:** LC-001

**Wireframes:** WF-009

**Trigger:** A fresh worker resumes the ticket.

**Course:**

1. They re-run the smoke check at 3f2a91c
2. They see 'baseline red' and the failing check
3. They record the blocker 'baseline red at 3f2a91c'

**Expected outcome:** No new feature work is started; the ticket shows blocked with 'baseline red at 3f2a91c' and the failing check named.

**Branches from:**

- **Scenario:** SC-001
- **Step:** 2

#### SC-004

**Context:** Book Harness PR 5 received a passing verdict from grok-build/worker1_elon at 8996527e. A later push moved the PR to revision a41c0d2; the workflow stage is unchanged and the smoke check passes.

**Journey:** J-001

**Stage:** ST-005

**Persona:** PER-001

**Variant:** exception

**Priority:** must

**Situation:** return

**Shown in:** report

**Lifecycles:** LC-001

**Wireframes:** WF-002

**Trigger:** A fresh worker resumes the ticket.

**Course:**

1. They see the smoke check pass at the baseline
2. They see the verdict marked 'covers 8996527e, not a41c0d2'
3. They record the next action 'request review of a41c0d2'

**Expected outcome:** The ticket does not show the PR as reviewed at a41c0d2; the next action is a review request for a41c0d2, and no merge or release was attempted.

**Branches from:**

- **Scenario:** SC-001
- **Step:** 3

#### SC-005

**Context:** The sponsor edited the next action in the tracker to 'hold until Rick decides Q-003' at 09:10; at 09:40 the holding worker recorded a new next action locally.

**Journey:** J-001

**Stage:** ST-002

**Stages:** ST-002, ST-003

**Persona:** PER-002

**Variant:** alternate

**Priority:** must

**Situation:** concurrent

**Shown in:** report

**Lifecycles:** LC-001

**Wireframes:** WF-003

**Trigger:** The holding worker syncs at 09:45.

**Course:**

1. They see a conflict on the Resume here section
2. They see both texts, who wrote each, and when
3. They keep the sponsor's text, add their own as a note, and give the reason

**Expected outcome:** Neither text is lost: the tracker and the shared record both show the sponsor's next action with the worker's text as a note, and the sync report lists the conflict, who resolved it and why.

#### SC-006

**Context:** A parent ticket with four subtasks held by four workers; worker 1 changes the parent's priority to P1, worker 2 changes its title, workers 3 and 4 change only their subtasks.

**Journey:** J-002

**Stage:** ST-009

**Stages:** ST-008, ST-009

**Persona:** PER-004

**Variant:** happy

**Priority:** should

**Situation:** concurrent

**Shown in:** report

**Wireframes:** WF-004

**Trigger:** The coordinator combines the four workers' changes.

**Course:**

1. They combine the four subtasks' work in one order
2. They see no conflict
3. They read that every field change from all four subtasks is present

**Expected outcome:** In whichever of the 24 orders the work is combined, the parent shows priority P1 and the new title, every subtask change is present, and no conflict is shown.

#### SC-007

**Context:** Workers 1 and 2 both retitle the parent: 'Ship resume check' and 'Ship cold-start fixture'.

**Journey:** J-002

**Stage:** ST-009

**Persona:** PER-004

**Variant:** exception

**Priority:** should

**Situation:** concurrent

**Shown in:** report

**Lifecycles:** LC-002

**Wireframes:** WF-004

**Trigger:** The coordinator combines the workers' changes.

**Course:**

1. They see one conflict on the parent's title
2. They see both titles, their authors and when each was made
3. They choose 'Ship resume check' and record why

**Expected outcome:** The parent's title is the chosen one, the conflict shows resolved by the coordinator with the reason, and in no combine order was either title applied without the conflict.

**Branches from:**

- **Scenario:** SC-006
- **Step:** 2

#### SC-008

**Context:** Two sync runs run within 3 seconds of each other for a new subtask with no ticket yet; the tracker's search lags 5 seconds.

**Journey:** J-002

**Stage:** ST-010

**Persona:** PER-004

**Variant:** exception

**Priority:** should

**Situation:** concurrent

**Shown in:** report

**Wireframes:** WF-011

**Trigger:** Both sync runs create a ticket.

**Course:**

1. They read the second run's sync report
2. They see both tickets named, with their links
3. They see the earlier ticket proposed as the survivor

**Expected outcome:** The same run's sync report names both tickets for the subtask, with their links and the proposed survivor; repairing it is the coordinator's next decision (TR-011).

**Branches from:**

- **Scenario:** SC-006
- **Step:** 1

#### SC-009

**Context:** A parent with four subtasks; three are done with verdicts, one is still in progress.

**Journey:** J-002

**Stage:** ST-012

**Stages:** ST-011, ST-012

**Persona:** PER-003

**Variant:** exception

**Priority:** should

**Situation:** return

**Shown in:** report

**Wireframes:** WF-005

**Trigger:** The coordinator asks the sponsor to close parent 'Ship resume check' while subtask 4 is in progress.

**Course:**

1. They read the readiness view
2. They see subtask 4 named as in progress
3. They see the close refused

**Expected outcome:** The parent stays open, and the refusal names the open subtask.

#### SC-010

**Context:** A ticket checkpointed 20 days ago; since then the work log was compacted every night and the ticket's prerequisite, closed 18 days ago, moved to the archive.

**Journey:** J-001

**Stage:** ST-004

**Stages:** ST-004, ST-005

**Persona:** PER-001

**Variant:** alternate

**Priority:** must

**Situation:** return

**Shown in:** report

**Lifecycles:** LC-001

**Wireframes:** WF-002

**Trigger:** A fresh worker resumes the ticket.

**Course:**

1. They read the checkpoint, unchanged by the compactions
2. They see the archived prerequisite listed as done
3. They see the next action shown as dependency-ready

**Expected outcome:** The checkpoint and the prerequisite's done status are both present, and the next action is shown as dependency-ready.

#### SC-011

**Context:** Release 0.2.0's design snapshot carries 3 annotations; the sponsor accepted 1, declined 1 with a reason, and left 1 open.

**Journey:** J-004

**Stage:** ST-017

**Persona:** PER-003

**Variant:** happy

**Priority:** should

**Situation:** return

**Shown in:** report

**Wireframes:** WF-007

**Trigger:** The coordinator republishes at the next meaningful release.

**Course:**

1. They open the new snapshot
2. They see its source version, revision and date
3. They see the open annotation, and the declined one with its reason

**Expected outcome:** The new snapshot shows 1 open and 1 declined annotation, and the accepted change in the text.

#### SC-012

**Context:** As SC-011, but the annotated paragraph was rewritten by the accepted change, so the open note no longer has its anchor.

**Journey:** J-004

**Stage:** ST-017

**Persona:** PER-003

**Variant:** exception

**Priority:** should

**Situation:** return

**Shown in:** report

**Wireframes:** WF-007

**Trigger:** The coordinator republishes.

**Course:**

1. They open the new snapshot
2. They see the annotation in a 'notes whose text moved' list
3. They reattach it to the new paragraph or close it

**Expected outcome:** The annotation is still visible after the republish, listed as moved, and not deleted.

**Branches from:**

- **Scenario:** SC-011
- **Step:** 3

#### SC-013

**Context:** A board with no handoffs in the last 14 days.

**Journey:** J-003

**Stage:** ST-013

**Persona:** PER-003

**Variant:** exception

**Priority:** should

**Situation:** first-use

**Shown in:** report

**Wireframes:** WF-008

**Trigger:** The sponsor opens the recent activity view.

**Course:**

1. They ask for recent activity
2. They see 'no handoffs, status changes or blockers in the last 14 days'

**Expected outcome:** The sponsor sees 'no handoffs, status changes or blockers in the last 14 days' and no other entries.

#### SC-014

**Context:** Ticket 270 is in progress and its checkpoint state is none: no checkpoint has been recorded.

**Journey:** J-001

**Stage:** ST-005

**Persona:** PER-001

**Variant:** alternate

**Priority:** must

**Situation:** first-use

**Shown in:** report

**Lifecycles:** LC-001

**Wireframes:** WF-002

**Trigger:** A fresh worker opens the ticket.

**Course:**

1. They open the ticket with no transcript
2. They see the checkpoint state 'none'
3. They see no next action invented for them

**Expected outcome:** The worker sees 'no checkpoint' and does not take an action the ticket did not record.

#### SC-015

**Context:** The holding worker has just taken the one permitted action on ticket 270. The checkpoint state is current.

**Journey:** J-001

**Stage:** ST-006

**Stages:** ST-006, ST-003

**Persona:** PER-002

**Variant:** happy

**Priority:** must

**Situation:** return

**Shown in:** report

**Lifecycles:** LC-001

**Wireframes:** WF-001

**Trigger:** The worker closes the ticket.

**Course:**

1. They record the new checkpoint for the action they took
2. They close the ticket
3. They see the last checkpoint kept with the closed ticket

**Expected outcome:** The ticket's checkpoint state is closed, and the last checkpoint is still readable on the closed ticket.

#### SC-016

**Context:** As SC-011, but the sponsor has not named this release as meaningful.

**Journey:** J-004

**Stage:** ST-017

**Persona:** PER-004

**Variant:** exception

**Priority:** should

**Situation:** return

**Shown in:** report

**Wireframes:** WF-007

**Trigger:** The coordinator is about to republish.

**Course:**

1. They see the open annotation still on the current snapshot
2. They see the republish refused
3. They see the reason 'wait for a release the sponsor names as meaningful'

**Expected outcome:** The snapshot is not republished, and the open annotation stays on the current snapshot.

**Branches from:**

- **Scenario:** SC-011
- **Step:** 1

### Lifecycles in detail

#### LC-001

**Subject:** a ticket's checkpoint

**States:**

- **Name:** none
  - **Meaning:** The ticket has no checkpoint yet.
- **Name:** current
  - **Meaning:** The checkpoint names the ticket's current revision.
- **Name:** stale
  - **Meaning:** The ticket's revision moved on since the checkpoint was written.
- **Name:** in-conflict
  - **Meaning:** Two different texts were written for the Resume here section and neither has been chosen.
- **Name:** superseded
  - **Meaning:** A newer checkpoint replaced it; it stays in the ticket's history.
- **Name:** closed
  - **Meaning:** The ticket closed; the last checkpoint is kept with the closed ticket.

**Initial:** none

**Final:**

- closed
- superseded

**Transitions:**

- **From:** none
  - **To:** current
  - **When:** The holding worker records a checkpoint
  - **Rule:** Only the claim holder records a next action (TR-001)
  - **By:** PER-002
- **From:** current
  - **To:** stale
  - **When:** A new revision of the artifact appears
  - **Rule:** Any revision change marks the checkpoint stale; nobody decides it
  - **By:** automatic: no one decides
- **From:** current
  - **To:** superseded
  - **When:** A worker records a new checkpoint after a permitted action
  - **Rule:** Only the claim holder records a next action; any worker may record a blocker (TR-007, FR-012)
  - **By:** PER-001
- **From:** current
  - **To:** in-conflict
  - **When:** The tracker text and the local text both changed since the last sync
  - **Rule:** A conflict is shown, never resolved by order (TR-002)
  - **By:** PER-002
- **From:** in-conflict
  - **To:** current
  - **When:** The holding worker chooses which text stands
  - **Rule:** A text the sponsor wrote stands unless the sponsor agrees; the sponsor may override (TR-002)
  - **By:** PER-002
- **From:** stale
  - **To:** superseded
  - **When:** The resuming worker records a new checkpoint
  - **Rule:** Only the claim holder records a next action; any worker may record a blocker (TR-007, FR-012)
  - **By:** PER-001
- **From:** current
  - **To:** closed
  - **When:** The ticket closes
  - **Rule:** The ticket closes by the board's close rule (FR-011). TR-013 is the sponsor's approval of a parent close and does not apply to this transition.
  - **By:** PER-002

#### LC-002

**Subject:** a same-field conflict

**States:**

- **Name:** open
  - **Meaning:** Two values for one field are shown and neither is applied.
- **Name:** resolved
  - **Meaning:** A person or the coordinator chose a value and recorded why.
- **Name:** overridden
  - **Meaning:** The sponsor replaced the chosen value.

**Initial:** open

**Final:**

- resolved
- overridden

**Transitions:**

- **From:** open
  - **To:** resolved
  - **When:** The coordinator chooses a value
  - **Rule:** The choice records who and why (TR-010)
  - **By:** PER-004
- **From:** resolved
  - **To:** overridden
  - **When:** The sponsor disagrees
  - **Rule:** The sponsor may override any agent decision (TR-010)
  - **By:** PER-003

<!-- /prd-forge:details -->
