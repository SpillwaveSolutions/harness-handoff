---
id: harness-handoff-wireframes
kind: wireframes
schema: prd-forge/wireframes@1
title: Wireframes
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 7
order: 85
score: 97
blocking: 0
graded: 2026-12-12
wireframes:
  - id: WF-001
    title: The Resume here section on a ticket
    type: report
    persona: PER-006
    journey_stage: ST-003
    illustrates: [FR-001, FR-003, FR-005, FR-012]
    shows:
      - Who wrote the checkpoint, and when
      - The baseline revision and its smoke check result
      - "The artifact's full link and exact revision"
      - The one next action, or the blocker with its link
      - Evidence, each with the revision it ran on
  - id: WF-002
    title: What the resuming worker sees before acting
    type: report
    persona: PER-001
    journey_stage: ST-005
    illustrates: [FR-002, FR-007, FR-008, FR-009, FR-010, FR-027, FR-029]
    shows:
      - The current revision and the baseline result
      - Each piece of evidence, current or stale
      - Each verdict and approval, and the revision it covers
      - Prerequisites, done or waiting
      - Pending gates, with links
      - Who holds the claim, with a link, and who you are
      - Whether the next action is permitted
  - id: WF-003
    title: The sync report
    type: report
    persona: PER-002
    journey_stage: ST-002
    illustrates: [FR-004, FR-006, FR-018, FR-030]
    shows:
      - Each field replaced, with before and after
      - Each conflict, with both texts, authors and times
      - Each duplicate ticket, with a link for each ticket and the survivor
  - id: WF-004
    title: Conflicts and late changes after combining work
    type: report
    persona: PER-004
    journey_stage: ST-009
    illustrates: [FR-015, FR-016, FR-017, FR-031]
    shows:
      - The item and field in conflict
      - Each value with its author and when it was made
      - What the coordinator must do next
      - Late changes to closed items, waiting for a decision
  - id: WF-005
    title: Is the parent ready to close?
    type: report
    persona: PER-003
    journey_stage: ST-012
    illustrates: [FR-019, FR-020, FR-028]
    shows:
      - Each subtask with its state
      - Its verdict and the revision it covers
      - Whether its evidence is current
      - The close decision available
  - id: WF-006
    title: Recent activity
    type: report
    persona: PER-003
    journey_stage: ST-013
    illustrates: [FR-021]
    shows:
      - The window shown
      - Each handoff with ticket and workers
      - Status and priority changes
      - Blockers with their links
  - id: WF-007
    title: A republished snapshot with open notes
    type: report
    persona: PER-003
    journey_stage: ST-017
    illustrates: [FR-025]
    shows:
      - The source version, revision and date
      - Open annotations
      - Declined annotations with reasons
      - Notes whose text moved, including one note that lost its paragraph
  - id: WF-008
    title: Recent activity with nothing in the window
    type: report
    persona: PER-003
    journey_stage: ST-013
    state_of: WF-006
    illustrates: [FR-021]
    shows:
      - The window shown
      - That nothing happened in it
  - id: WF-009
    title: Baseline red before acting
    type: report
    persona: PER-001
    journey_stage: ST-004
    state_of: WF-002
    illustrates: [FR-008]
    shows:
      - The baseline result and revision
      - The failing check
      - What the worker must do
  - id: WF-011
    title: The same run names both duplicate tickets
    type: report
    persona: PER-004
    journey_stage: ST-010
    state_of: WF-003
    illustrates: [FR-018]
    shows:
      - Both tickets, each with a link, and the proposed survivor
      - That this same run's report names both
  - id: WF-012
    title: Session end with a missing checkpoint
    type: report
    persona: PER-004
    journey_stage: ST-001
    illustrates: [FR-032]
    shows:
      - Which session ended
      - Each in-progress ticket that session changed
      - Whether that ticket has a checkpoint from the session
      - That the coordinator is told about each ticket with none
  - id: WF-010
    title: Resume here when the next step is blocked
    type: report
    persona: PER-001
    journey_stage: ST-006
    state_of: WF-001
    illustrates: [FR-012]
    shows:
      - Who wrote the checkpoint, and when
      - The baseline revision and its smoke check result
      - "The artifact's full link and exact revision"
      - The blocker, with its link, in place of a next action
      - Evidence, each with the revision it ran on
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-functional-requirements, kind: functional-requirements, path: ./08-functional-requirements.md, title: "Functional requirements" }
  next: { id: harness-handoff-nonfunctional-requirements, kind: nonfunctional-requirements, path: ./09-nonfunctional-requirements.md, title: "Non-functional requirements" }
  related:
    - { id: harness-handoff-functional-requirements, kind: functional-requirements, path: ./08-functional-requirements.md, title: "Functional requirements" }
---

# Wireframes

12 report sketches, four of them empty, blocked or error states of another. Each sketch is an illustration, not a design; every mark is explained in order.

## WF-001 The Resume here section on a ticket

Illustration, not a design. Illustrates FR-001, FR-003, FR-005, FR-012. PER-006 sees it at ST-003.

```wireframe
Resume here  (Sam, 2026-12-10 12:17)            <1>
Baseline: 8996527e  smoke check: passed          <2>
Artifact: Book Harness PR 5 (full link)          <3>
  revision 8996527e
Next: route the review to worker1_elon            <4>
Evidence:                                         <5>
  - PR checks green @ 8996527e   current
```

## WF-002 What the resuming worker sees before acting

Illustration, not a design. Illustrates FR-002, FR-007, FR-008, FR-009, FR-010, FR-027. PER-001 sees it at ST-005.

```wireframe
Ticket 270  Book Harness review   you: worker2_sam
Current a41c0d2 (sync 09:45)  base 8996527e: green <1>
Evidence:                                       <2>
  PR checks @ 8996527e ......... stale
Verdict: worker1_elon @ 8996527e only           <3>
Prerequisites: 2 of 2 done                      <4>
Gate pending: review of a41c0d2 (link)          <5>
Claim: holder (link), not you                    <6>
Next action: NOT PERMITTED - claim mismatch     <7>
```

## WF-003 The sync report

Illustration, not a design. Illustrates FR-004, FR-006, FR-018. PER-002 sees it at ST-002.

```wireframe
Sync report  2026-12-12 09:45
Replaced:                                       <1>
  #270 title: 'Review' -> 'Review PR 5'
Conflicts:                                      <2>
  #270 Resume here, next action:
    Rick 09:10  'hold until Rick decides Q-003'
    Sam  09:40  'route review to worker1_elon'
Duplicates:                                     <3>
  #461 (link), #462 (link); keep #461
```

## WF-004 Conflicts and late changes after combining work

Illustration, not a design. Illustrates FR-015, FR-016, FR-017. PER-004 sees it at ST-009.

```wireframe
After combining work: 1 conflict, 1 late change
Parent 'Ship resume check'  field: title        <1>
  'Ship resume check'        worker1  12-11     <2>
  'Ship cold-start fixture'  worker2  12-11
Choose a value and give a reason                <3>
Late change to a closed item:                   <4>
  #233 priority -> high  (worker3, 11-20)
```

## WF-005 Is the parent ready to close?

Illustration, not a design. Illustrates FR-019, FR-020, FR-028. PER-003 sees it at ST-012.

```wireframe
Parent 'Ship resume check'   4 subtasks
Subtask  State <1>     Verdict <2>  Evidence <3>
1        done          a41c0d2      current
2        done          77be010      current
3        done          0c9d3aa      stale
4        in progress   none         none
Close: refused - 4 open, 3 stale                <4>
```

## WF-006 Recent activity

Illustration, not a design. Illustrates FR-021. PER-003 sees it at ST-013.

```wireframe
Recent activity, last 14 days                   <1>
12-10 #270 handoff Quinn -> Sam                 <2>
12-11 #430 status new -> review                 <3>
      #430 priority medium -> high
12-11 #270 blocked: claim mismatch (link)       <4>
```

## WF-007 A republished snapshot with open notes

Illustration, not a design. Illustrates FR-025. PER-003 sees it at ST-017.

```wireframe
Design v0.3.0 @ 5e1f2ab  2027-04-02              <1>
Open notes: 1                                    <2>
  N-004 'name the smoke check' (Rick)
Declined: N-002 - out of scope for 0.3           <3>
Moved: N-004 lost its paragraph                 <4>
```

## WF-008 Recent activity with nothing in the window

Illustration, not a design. Illustrates FR-021. PER-003 sees it at ST-013. A state of WF-006.

```wireframe
Recent activity, last 14 days                   <1>
No handoffs, status changes or blockers         <2>
```

## WF-009 Baseline red before acting

Illustration, not a design. Illustrates FR-008. PER-001 sees it at ST-004. A state of WF-002.

```wireframe
Ticket 270  Book Harness review   you: worker2_sam
Baseline 8996527e: RED                          <1>
Failing: smoke check 'build and open the book'  <2>
Stop new work; record a blocker                 <3>
```

## WF-011 The same run names both duplicate tickets

Illustration, not a design. Illustrates FR-018. PER-004 sees it at ST-010. A state of WF-003.

```wireframe
Sync report  2026-12-12 09:45
Duplicates:                                     <1>
  #461 (link), #462 (link); keep #461
This run names both keys                         <2>
```

## WF-012 Session end with a missing checkpoint

Illustration, not a design. Illustrates FR-032. PER-004 sees it at ST-001.

```wireframe
Session end  worker2_sam                        <1>
#270 in progress   no checkpoint                <2>
#430 in progress   checkpoint 12:17             <3>
Coordinator told: #270                          <4>
```

## WF-010 Resume here when the next step is blocked

Illustration, not a design. Illustrates FR-012. PER-001 sees it at ST-006. A blocked state of WF-001.

```wireframe
Resume here  (Sam, 2026-12-10 12:17)            <1>
Baseline: 8996527e  smoke check: passed          <2>
Artifact: Book Harness PR 5 (full link)          <3>
Next: BLOCKED claim mismatch (link)              <4>
Evidence:                                         <5>
  - PR checks green @ 8996527e   current
```

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### WF-001

**Title:** The Resume here section on a ticket

**Type:** report

**Persona:** PER-006

**Journey stage:** ST-003

**Illustrates:** FR-001, FR-003, FR-005, FR-012

**Shows:**

1. Who wrote the checkpoint, and when
2. The baseline revision and its smoke check result
3. The artifact's full link and exact revision
4. The one next action, or the blocker with its link
5. Evidence, each with the revision it ran on

### WF-002

**Title:** What the resuming worker sees before acting

**Type:** report

**Persona:** PER-001

**Journey stage:** ST-005

**Illustrates:** FR-002, FR-007, FR-008, FR-009, FR-010, FR-027, FR-029

**Shows:**

1. The current revision and the baseline result
2. Each piece of evidence, current or stale
3. Each verdict and approval, and the revision it covers
4. Prerequisites, done or waiting
5. Pending gates, with links
6. Who holds the claim, with a link, and who you are
7. Whether the next action is permitted

### WF-003

**Title:** The sync report

**Type:** report

**Persona:** PER-002

**Journey stage:** ST-002

**Illustrates:** FR-004, FR-006, FR-018, FR-030

**Shows:**

1. Each field replaced, with before and after
2. Each conflict, with both texts, authors and times
3. Each duplicate ticket, with a link for each ticket and the survivor

### WF-004

**Title:** Conflicts and late changes after combining work

**Type:** report

**Persona:** PER-004

**Journey stage:** ST-009

**Illustrates:** FR-015, FR-016, FR-017, FR-031

**Shows:**

1. The item and field in conflict
2. Each value with its author and when it was made
3. What the coordinator must do next
4. Late changes to closed items, waiting for a decision

### WF-005

**Title:** Is the parent ready to close?

**Type:** report

**Persona:** PER-003

**Journey stage:** ST-012

**Illustrates:** FR-019, FR-020, FR-028

**Shows:**

1. Each subtask with its state
2. Its verdict and the revision it covers
3. Whether its evidence is current
4. The close decision available

### WF-006

**Title:** Recent activity

**Type:** report

**Persona:** PER-003

**Journey stage:** ST-013

**Illustrates:** FR-021

**Shows:**

1. The window shown
2. Each handoff with ticket and workers
3. Status and priority changes
4. Blockers with their links

### WF-007

**Title:** A republished snapshot with open notes

**Type:** report

**Persona:** PER-003

**Journey stage:** ST-017

**Illustrates:** FR-025

**Shows:**

1. The source version, revision and date
2. Open annotations
3. Declined annotations with reasons
4. Notes whose text moved, including one note that lost its paragraph

### WF-008

**Title:** Recent activity with nothing in the window

**Type:** report

**Persona:** PER-003

**Journey stage:** ST-013

**Illustrates:** FR-021

**Shows:**

1. The window shown
2. That nothing happened in it

**State of:** WF-006

### WF-009

**Title:** Baseline red before acting

**Type:** report

**Persona:** PER-001

**Journey stage:** ST-004

**Illustrates:** FR-008

**Shows:**

1. The baseline result and revision
2. The failing check
3. What the worker must do

**State of:** WF-002

### WF-011

**Title:** The same run names both duplicate tickets

**Type:** report

**Persona:** PER-004

**Journey stage:** ST-010

**Illustrates:** FR-018

**Shows:**

1. Both tickets, each with a link, and the proposed survivor
2. That this same run's report names both

**State of:** WF-003

### WF-012

**Title:** Session end with a missing checkpoint

**Type:** report

**Persona:** PER-004

**Journey stage:** ST-001

**Illustrates:** FR-032

**Shows:**

1. Which session ended
2. Each in-progress ticket that session changed
3. Whether that ticket has a checkpoint from the session
4. That the coordinator is told about each ticket with none

### WF-010

**Title:** Resume here when the next step is blocked

**Type:** report

**Persona:** PER-001

**Journey stage:** ST-006

**Illustrates:** FR-012

**Shows:**

1. Who wrote the checkpoint, and when
2. The baseline revision and its smoke check result
3. The artifact's full link and exact revision
4. The blocker, with its link, in place of a next action
5. Evidence, each with the revision it ran on

**State of:** WF-001

<!-- /prd-forge:details -->
