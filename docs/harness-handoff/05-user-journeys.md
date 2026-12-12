---
id: harness-handoff-journeys
kind: journeys
schema: prd-forge/journeys@1
title: User journeys
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 5
order: 50
score: 81
blocking: 0
graded: 2026-12-12
journeys:
  - id: J-001
    persona: PER-001
    goal: >-
      An in-progress ticket changes hands and the resuming worker, with no transcript, takes exactly the next permitted action or stops at a named blocker.
    trigger: >-
      The holding worker's session ends with the ticket still open.
    golden_thread: true
    objectives: [O-001, O-002, O-004]
    stages:
      - id: ST-001
        name: Holding worker records where the ticket stopped
        actor: Holding worker (PER-002)
        steps:
          - >-
            The holding worker names the last revision that passed its smoke check, and the check
          - It names the current artifact by its full link and exact revision
          - It names one next action, or one blocker with its link
          - It lists each piece of evidence with the revision it ran on
        acceptance:
          - >-
            Given a ticket in progress, when the holding worker records a checkpoint naming one next action, a full artifact link and a revision, then the ticket shows that checkpoint with the time and the worker who wrote it.
        decision: Which single next action, or which blocker, to record
        inputs:
          - The work done this session
          - Checks run and their results
        outputs:
          - A checkpoint on the ticket
      - id: ST-002
        name: Holding worker syncs the checkpoint to the tracker
        actor: Holding worker (PER-002)
        steps:
          - The holding worker syncs
          - It reads the sync report, which names every tracker field replaced
          - >-
            If someone changed the Resume here section in the tracker since the last sync, it sees a conflict and both texts
          - >-
            It hands off: the ticket is now readable by people in the tracker
        acceptance:
          - >-
            Given a checkpoint on the ticket, when the holding worker syncs, then the tracker ticket shows the same Resume here section and the sync report names it as changed.
        decision: Sync now, or resolve a reported conflict first
        inputs:
          - The checkpoint
        outputs:
          - The Resume here section on the tracker ticket
          - A sync report
      - id: ST-003
        name: A person reads the ticket in the tracker and may correct it
        actor: Tracker reader (PER-006)
        steps:
          - The tracker reader opens the ticket in their tracker
          - They read the Resume here section
          - They correct the next action in place, or leave it
          - >-
            The holding worker's or coordinator's next sync brings the correction back; the actor changes to the resuming worker
        acceptance:
          - >-
            Given a Resume here section the tracker reader corrected in the tracker, when the next sync runs, then the tracker still shows the corrected text, or shows that a conflict is waiting with both texts.
        decision: Leave the section as it is, or correct it
        inputs:
          - The tracker ticket
        outputs:
          - Possibly an edited Resume here section
      - id: ST-004
        name: Resuming worker opens the ticket cold and checks the baseline
        actor: Resuming worker (PER-001)
        steps:
          - >-
            The coordinator hands the ticket to a fresh worker; the board's claim record names who holds it
          - It reads the checkpoint, with no transcript
          - It re-runs the recorded smoke check on the recorded baseline revision
        acceptance:
          - >-
            Given a checkpoint whose smoke check passes today, when the resuming worker re-runs it, then the worker sees 'baseline green' and the revision.
          - >-
            Given a checkpoint whose smoke check fails today, when the resuming worker re-runs it, then the worker sees 'baseline red' and that new work must stop.
        decision: "Baseline green: continue; baseline red: stop new work"
        inputs:
          - The Resume here section on the tracker ticket, as corrected at ST-003
          - The checkpoint
          - The repository
        outputs:
          - The smoke check result
      - id: ST-005
        name: Resuming worker checks evidence, gates and the claim
        actor: Resuming worker (PER-001)
        steps:
          - >-
            It sees each piece of evidence marked current or stale for the current revision
          - >-
            It sees any pending gate, approval or claim mismatch with a link to its authoritative record
          - It sees whether the recorded next action is permitted for it now
        acceptance:
          - >-
            Given evidence recorded for revision A and a current revision B, when the resuming worker reads the checkpoint, then that evidence is shown as stale and no approval for A is shown as covering B.
          - >-
            Given a review of the current revision is pending, when the resuming worker reads the checkpoint, then the next action is shown as not permitted and the gate is named with its link.
        decision: Is the next action permitted for me now, or must I stop?
        inputs:
          - The checkpoint
          - The claim and gate records
        outputs:
          - A permitted action, or a named blocker
      - id: ST-006
        name: Resuming worker acts, or stops, and records a new checkpoint
        actor: Resuming worker (PER-001)
        steps:
          - >-
            It takes the permitted next action, or records the blocker and who can clear it
          - >-
            It records a new checkpoint for the new revision; the earlier one stays in the ticket's history
        acceptance:
          - >-
            Given a permitted next action, when the resuming worker completes it, then the ticket shows a new checkpoint naming the new revision and the earlier checkpoint is still in the ticket's history.
          - >-
            Given a claim mismatch, when the resuming worker stops, then the ticket shows status blocked, the blocker, its link and who can clear it.
        decision: Act, or stop at the blocker
        inputs:
          - The permitted action
        outputs:
          - A new checkpoint
          - Possibly a blocked ticket
    pain_points:
      - pain: >-
          The handoff names an artifact by a short number that means something else on the board
        stage: ST-001
        need: Name the artifact by its full link and exact revision
      - pain: My correction in the tracker vanished at the next sync
        stage: ST-003
        need: Bring tracker edits back, or show a conflict
      - pain: I cannot tell whether evidence is about the revision in front of me
        stage: ST-005
        need: Mark each piece of evidence current or stale
      - pain: I learn of a claim mismatch only when the board refuses my action
        stage: ST-005
        need: Show the claim and any pending gate before I act
    needs:
      - Name the artifact by its full link and exact revision
      - Bring tracker edits back, or show a conflict
      - Mark each piece of evidence current or stale
      - Show the claim and any pending gate before I act
    end_state: >-
      The ticket has moved forward by exactly the next permitted action with a checkpoint for the new revision, or it is stopped at a named blocker linking its authoritative record; nothing completed was redone and no gate was passed.
  - id: J-002
    persona: PER-004
    goal: >-
      A parent ticket is split into four subtasks worked in parallel, combined without silent loss, synced without unreported duplicates, and closed only on current evidence.
    trigger: The coordinator decides a parent ticket needs parallel work.
    golden_thread: false
    objectives: [O-002, O-003, O-004]
    stages:
      - id: ST-007
        name: Coordinator delegates subtasks
        actor: Coordinator (PER-004)
        steps:
          - The coordinator creates four subtasks under the parent
          - Each subtask gets its own holder and its own checkpoint
          - The actor changes from the coordinator to the holding workers
        acceptance:
          - >-
            Given a parent ticket, when the coordinator delegates four subtasks, then each subtask names the parent, its holder and an empty checkpoint.
        decision: Which worker takes which subtask
        inputs:
          - The parent ticket
        outputs:
          - Four subtasks
      - id: ST-008
        name: Workers change their items in parallel
        actor: Holding worker (PER-002)
        steps:
          - >-
            Each worker changes its subtask, and sometimes the parent, at the same time as the others
          - Two workers may change the same field of the same item
        acceptance:
          - >-
            Given two workers changed different fields of the parent at the same time, when the coordinator combines their changes in either order, then both changes are present.
        decision: What to change in the items it holds
        inputs:
          - Its subtask
        outputs:
          - Changes not yet combined
      - id: ST-009
        name: Coordinator combines the work and sees conflicts
        actor: Coordinator (PER-004)
        steps:
          - >-
            The coordinator combines the four workers' changes; the actor changes from the workers to the coordinator
          - They see a conflict for every field given two different values
          - They choose a value, or ask the sponsor
        acceptance:
          - >-
            Given two workers gave one item two different titles, when the coordinator combines their changes in any order, then a conflict shows both titles and their authors, and neither is applied silently.
        decision: Which value wins a same-field conflict
        inputs:
          - "The four workers' changes"
        outputs:
          - Combined items
          - A conflict list
      - id: ST-010
        name: Coordinator syncs to the tracker
        actor: Coordinator (PER-004)
        steps:
          - The coordinator syncs
          - >-
            The report names every replaced field and any duplicate ticket created by a race, with both links
        acceptance:
          - >-
            Given two sync runs that both create the same new item's ticket, when the run ends, then its report names both tickets and which one survives.
        decision: Sync as reported, or repair a duplicate first
        inputs:
          - Combined items
        outputs:
          - Tracker tickets
          - A sync report
      - id: ST-011
        name: "Reviewer checks each subtask's evidence at its revision"
        actor: Reviewer (PER-005)
        steps:
          - >-
            The coordinator routes a review naming each subtask's revision; the actor changes to the reviewer
          - The reviewer sees evidence for each named revision, marked current or stale
          - The reviewer gives a verdict per revision
          - >-
            When the verdict accepts current evidence, the holder closes the subtask; the actor changes from the reviewer to the holder for that close, then to the sponsor
        handoff: The holding worker, to close the subtask, then the sponsor for the parent close
        acceptance:
          - >-
            Given a subtask whose evidence ran on an earlier revision, when the reviewer opens it, then that evidence is shown as stale.
        decision: Accept or reject the evidence for each revision
        inputs:
          - Subtask revisions and evidence
        outputs:
          - Verdicts per revision
      - id: ST-012
        name: Sponsor approves closing the parent
        actor: Sponsor (PER-003)
        steps:
          - "The sponsor sees each subtask's state and verdict"
          - The sponsor approves the close, or sends it back
        acceptance:
          - >-
            Given a parent with one subtask still open, when closing is requested, then the close is refused and the open subtask is named.
          - >-
            Given every subtask done with a verdict on its current revision, when the sponsor approves the close, then the parent closes with the sponsor's name and the date.
        decision: Approve closing the parent
        inputs:
          - Subtask states and verdicts
        outputs:
          - A closed parent, or a refusal naming what is missing
    pain_points:
      - pain: A conflicting edit was settled by combine order, not by anyone
        stage: ST-009
        need: Show every same-field conflict with both values
      - pain: A race created a second ticket and I found it days later
        stage: ST-010
        need: Report duplicates in the same run
      - pain: The parent closed while a subtask was still open
        stage: ST-012
        need: Refuse a close while a subtask is open or lacks current evidence
    needs:
      - Show every same-field conflict with both values
      - Report duplicates in the same run
      - Refuse a close while a subtask is open or lacks current evidence
    end_state: >-
      The parent is closed with every subtask closed on evidence for its revision, every same-field disagreement resolved by a named person, and one tracker ticket per item.
  - id: J-003
    persona: PER-003
    goal: The sponsor sees recent activity across tickets and records what to steer, without reading a transcript.
    trigger: The sponsor sits down to review the board.
    golden_thread: false
    objectives: [O-005]
    stages:
      - id: ST-013
        name: Sponsor reads recent activity
        actor: Sponsor (PER-003)
        steps:
          - The sponsor opens the recent activity view for the last 14 days
          - >-
            They see who picked up what, status and priority changes, handoffs and blockers, each linked to its ticket
        acceptance:
          - >-
            Given 3 handoffs in the last 14 days, when the sponsor opens the recent activity view, then all 3 appear with their tickets and workers.
        decision: What to steer next
        inputs:
          - Ticket history
        outputs:
          - A list of recent activity
        handoff: The sponsor, to record what to steer (ST-018)
      - id: ST-018
        name: Sponsor records what to steer
        actor: Sponsor (PER-003)
        steps:
          - The sponsor writes the steer on the ticket it concerns
          - The comment names the ticket
        acceptance:
          - >-
            Given the recent activity view, when the sponsor records a steer on a ticket, then that ticket shows the comment and who wrote it.
        decision: What to steer next
        handoff: The tracker reader, when a snapshot is published, to leave an annotation (J-004)
        inputs:
          - A list of recent activity
        outputs:
          - A steer recorded on a ticket
    pain_points:
      - pain: I cannot see what happened this week without reading transcripts
        stage: ST-013
        need: A recent activity view over the existing history
    needs:
      - A recent activity view over the existing history
    end_state: >-
      The sponsor has reviewed the board's recent activity without a transcript and recorded what to steer on the tickets it concerns.
  - id: J-004
    persona: PER-006
    goal: Wiki feedback is answered, and no unresolved annotation is lost on a republish.
    trigger: A new snapshot is published to the wiki.
    golden_thread: false
    objectives: [O-005]
    stages:
      - id: ST-014
        name: A person annotates a wiki snapshot
        actor: Tracker reader (PER-006)
        steps:
          - The reader adds a note to a published plan or design page
          - The note is acknowledged with an identifier
        acceptance:
          - >-
            Given a published snapshot, when a reader adds a note, then the note is acknowledged with an identifier the reader can see.
        decision: What feedback to leave
        inputs:
          - A wiki snapshot
        outputs:
          - An acknowledged annotation
        handoff: The coordinator, to propose how to answer each annotation
      - id: ST-015
        name: Coordinator proposes a change from the annotations
        actor: Coordinator (PER-004)
        steps:
          - >-
            The coordinator turns each open annotation into a proposed change to the source document
          - Each proposed change names the annotation it answers
        acceptance:
          - >-
            Given 2 open annotations, when the coordinator proposes changes, then each proposed change names the annotation it answers.
        decision: How to answer each annotation
        inputs:
          - Open annotations
        outputs:
          - A proposed change
        handoff: The sponsor, to accept or decline each part
      - id: ST-016
        name: Sponsor reviews the proposed change
        actor: Sponsor (PER-003)
        steps:
          - The sponsor accepts or declines each part of the proposed change
          - An accepted part is applied to the source document; a declined part is not
          - A declined annotation records the reason
        acceptance:
          - >-
            Given a proposed change answering 2 annotations, when the sponsor declines one, then that annotation shows 'declined' and the reason.
        decision: Accept or decline each answer
        inputs:
          - The proposed change
        outputs:
          - Accepted and declined answers
          - Accepted parts applied to the source
        handoff: The coordinator, to republish at a release the sponsor names as meaningful
      - id: ST-017
        name: The next meaningful release republishes the snapshot
        actor: Coordinator (PER-004)
        steps:
          - The coordinator republishes at a release the sponsor names as meaningful
          - The page shows the source version, revision and date
          - Unresolved annotations are still visible
        acceptance:
          - >-
            Given 1 unresolved annotation, when the snapshot is republished, then the annotation is still visible on the new snapshot.
        decision: Republish now, or wait for a meaningful release
        inputs:
          - The accepted changes
        outputs:
          - A new snapshot
    pain_points:
      - pain: My wiki feedback disappears at the next sync
        stage: ST-017
        need: Carry unresolved annotations across a republish
    needs:
      - Carry unresolved annotations across a republish
    end_state: >-
      Every annotation is accepted, declined with a reason, or still visible on the latest snapshot.
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-personas, kind: personas, path: ./04-personas.md, title: "Users and personas" }
  next: { id: harness-handoff-scenarios, kind: scenarios, path: ./06-scenarios.md, title: "Scenarios" }
  related:
    - { id: harness-handoff-personas, kind: personas, path: ./04-personas.md, title: "Users and personas" }
    - { id: harness-handoff-functional-requirements, kind: functional-requirements, path: ./08-functional-requirements.md, title: "Functional requirements" }
    - { id: harness-handoff-decision-rights, kind: decision-rights, path: ./11-decision-rights.md, title: "Decision rights and trust rules" }
---

# User journeys

Four journeys. J-001 is the golden thread: a handoff and a cold resume. J-002 is parallel delegation to an evidenced parent close. J-003 is recent activity. J-004 is wiki feedback. Release 1 covers J-001 only; J-002 is release 2; J-003 and J-004 are release 3. Satisfaction scores are waiting on Rick (Q-012).

## J-001 — An in-progress ticket changes hands and the resuming worker, with no transcript, takes exactly the next permitted action or stops at a named blocker.

Golden thread. Trigger: The holding worker's session ends with the ticket still open.

| Stage | Name | Actor | Decision |
| --- | --- | --- | --- |
| ST-001 | Holding worker records where the ticket stopped | Holding worker (PER-002) | Which single next action, or which blocker, to record |
| ST-002 | Holding worker syncs the checkpoint to the tracker | Holding worker (PER-002) | Sync now, or resolve a reported conflict first |
| ST-003 | A person reads the ticket in the tracker and may correct it | Tracker reader (PER-006) | Leave the section as it is, or correct it |
| ST-004 | Resuming worker opens the ticket cold and checks the baseline | Resuming worker (PER-001) | Baseline green: continue; baseline red: stop new work |
| ST-005 | Resuming worker checks evidence, gates and the claim | Resuming worker (PER-001) | Is the next action permitted for me now, or must I stop? |
| ST-006 | Resuming worker acts, or stops, and records a new checkpoint | Resuming worker (PER-001) | Act, or stop at the blocker |

End state: The ticket has moved forward by exactly the next permitted action with a checkpoint for the new revision, or it is stopped at a named blocker linking its authoritative record; nothing completed was redone and no gate was passed.

Satisfaction scores per stage are the sponsor's to give and are not recorded (Q-012).

## J-002 — A parent ticket is split into four subtasks worked in parallel, combined without silent loss, synced without unreported duplicates, and closed only on current evidence.

 Trigger: The coordinator decides a parent ticket needs parallel work.

| Stage | Name | Actor | Decision |
| --- | --- | --- | --- |
| ST-007 | Coordinator delegates subtasks | Coordinator (PER-004) | Which worker takes which subtask |
| ST-008 | Workers change their items in parallel | Holding worker (PER-002) | What to change in the items it holds |
| ST-009 | Coordinator combines the work and sees conflicts | Coordinator (PER-004) | Which value wins a same-field conflict |
| ST-010 | Coordinator syncs to the tracker | Coordinator (PER-004) | Sync as reported, or repair a duplicate first |
| ST-011 | Reviewer checks each subtask's evidence at its revision | Reviewer (PER-005) | Accept or reject the evidence for each revision |
| ST-012 | Sponsor approves closing the parent | Sponsor (PER-003) | Approve closing the parent |

End state: The parent is closed with every subtask closed on evidence for its revision, every same-field disagreement resolved by a named person, and one tracker ticket per item.

Satisfaction scores per stage are the sponsor's to give and are not recorded (Q-012).

## J-003 — The sponsor sees recent activity across tickets and records what to steer, without reading a transcript.

Trigger: The sponsor sits down to review the board.

| Stage | Name | Actor | Decision |
| --- | --- | --- | --- |
| ST-013 | Sponsor reads recent activity | Sponsor (PER-003) | What to steer next |
| ST-018 | Sponsor records what to steer | Sponsor (PER-003) | What to steer next |

End state: The sponsor has reviewed the board's recent activity without a transcript and recorded what to steer.

Satisfaction scores per stage are waiting on Rick (Q-012).

## J-004 — Wiki feedback is answered, and no unresolved annotation is lost on a republish.

Trigger: A new snapshot is published to the wiki.

| Stage | Name | Actor | Decision |
| --- | --- | --- | --- |
| ST-014 | A person annotates a wiki snapshot | Tracker reader (PER-006) | What feedback to leave |
| ST-015 | Coordinator proposes a change from the annotations | Coordinator (PER-004) | How to answer each annotation |
| ST-016 | Sponsor reviews the proposed change | Sponsor (PER-003) | Accept or decline each answer |
| ST-017 | The next meaningful release republishes the snapshot | Coordinator (PER-004) | Republish now, or wait for a meaningful release |

End state: Every annotation is accepted, declined with a reason, or still visible on the latest snapshot.

Satisfaction scores per stage are the sponsor's to give and are not recorded (Q-012).

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### J-001

**Goal:** An in-progress ticket changes hands and the resuming worker, with no transcript, takes exactly the next permitted action or stops at a named blocker.

**Persona:** PER-001

**Trigger:** The holding worker's session ends with the ticket still open.

**Golden thread:** yes

**Objectives:** O-001, O-002, O-004

**Pain points:**

- **Pain:** The handoff names an artifact by a short number that means something else on the board
  - **Stage:** ST-001
  - **Need:** Name the artifact by its full link and exact revision
- **Pain:** My correction in the tracker vanished at the next sync
  - **Stage:** ST-003
  - **Need:** Bring tracker edits back, or show a conflict
- **Pain:** I cannot tell whether evidence is about the revision in front of me
  - **Stage:** ST-005
  - **Need:** Mark each piece of evidence current or stale
- **Pain:** I learn of a claim mismatch only when the board refuses my action
  - **Stage:** ST-005
  - **Need:** Show the claim and any pending gate before I act

**Needs:**

- Name the artifact by its full link and exact revision
- Bring tracker edits back, or show a conflict
- Mark each piece of evidence current or stale
- Show the claim and any pending gate before I act

**End state:** The ticket has moved forward by exactly the next permitted action with a checkpoint for the new revision, or it is stopped at a named blocker linking its authoritative record; nothing completed was redone and no gate was passed.

**Stages**

#### ST-001

**Name:** Holding worker records where the ticket stopped

**Actor:** Holding worker (PER-002)

**Steps:**

1. The holding worker names the last revision that passed its smoke check, and the check
2. It names the current artifact by its full link and exact revision
3. It names one next action, or one blocker with its link
4. It lists each piece of evidence with the revision it ran on

**Acceptance:**

1. Given a ticket in progress, when the holding worker records a checkpoint naming one next action, a full artifact link and a revision, then the ticket shows that checkpoint with the time and the worker who wrote it.

**Decision:** Which single next action, or which blocker, to record

**Inputs:**

- The work done this session
- Checks run and their results

**Outputs:** A checkpoint on the ticket

#### ST-002

**Name:** Holding worker syncs the checkpoint to the tracker

**Actor:** Holding worker (PER-002)

**Steps:**

1. The holding worker syncs
2. It reads the sync report, which names every tracker field replaced
3. If someone changed the Resume here section in the tracker since the last sync, it sees a conflict and both texts
4. It hands off: the ticket is now readable by people in the tracker

**Acceptance:**

1. Given a checkpoint on the ticket, when the holding worker syncs, then the tracker ticket shows the same Resume here section and the sync report names it as changed.

**Decision:** Sync now, or resolve a reported conflict first

**Inputs:** The checkpoint

**Outputs:**

- The Resume here section on the tracker ticket
- A sync report

#### ST-003

**Name:** A person reads the ticket in the tracker and may correct it

**Actor:** Tracker reader (PER-006)

**Steps:**

1. The tracker reader opens the ticket in their tracker
2. They read the Resume here section
3. They correct the next action in place, or leave it
4. The holding worker's or coordinator's next sync brings the correction back; the actor changes to the resuming worker

**Acceptance:**

1. Given a Resume here section the tracker reader corrected in the tracker, when the next sync runs, then the tracker still shows the corrected text, or shows that a conflict is waiting with both texts.

**Decision:** Leave the section as it is, or correct it

**Inputs:** The tracker ticket

**Outputs:** Possibly an edited Resume here section

#### ST-004

**Name:** Resuming worker opens the ticket cold and checks the baseline

**Actor:** Resuming worker (PER-001)

**Steps:**

1. The coordinator hands the ticket to a fresh worker; the board's claim record names who holds it
2. It reads the checkpoint, with no transcript
3. It re-runs the recorded smoke check on the recorded baseline revision

**Acceptance:**

1. Given a checkpoint whose smoke check passes today, when the resuming worker re-runs it, then the worker sees 'baseline green' and the revision.
2. Given a checkpoint whose smoke check fails today, when the resuming worker re-runs it, then the worker sees 'baseline red' and that new work must stop.

**Decision:** Baseline green: continue; baseline red: stop new work

**Inputs:**

- The Resume here section on the tracker ticket, as corrected at ST-003
- The checkpoint
- The repository

**Outputs:** The smoke check result

#### ST-005

**Name:** Resuming worker checks evidence, gates and the claim

**Actor:** Resuming worker (PER-001)

**Steps:**

1. It sees each piece of evidence marked current or stale for the current revision
2. It sees any pending gate, approval or claim mismatch with a link to its authoritative record
3. It sees whether the recorded next action is permitted for it now

**Acceptance:**

1. Given evidence recorded for revision A and a current revision B, when the resuming worker reads the checkpoint, then that evidence is shown as stale and no approval for A is shown as covering B.
2. Given a review of the current revision is pending, when the resuming worker reads the checkpoint, then the next action is shown as not permitted and the gate is named with its link.

**Decision:** Is the next action permitted for me now, or must I stop?

**Inputs:**

- The checkpoint
- The claim and gate records

**Outputs:** A permitted action, or a named blocker

#### ST-006

**Name:** Resuming worker acts, or stops, and records a new checkpoint

**Actor:** Resuming worker (PER-001)

**Steps:**

1. It takes the permitted next action, or records the blocker and who can clear it
2. It records a new checkpoint for the new revision; the earlier one stays in the ticket's history

**Acceptance:**

1. Given a permitted next action, when the resuming worker completes it, then the ticket shows a new checkpoint naming the new revision and the earlier checkpoint is still in the ticket's history.
2. Given a claim mismatch, when the resuming worker stops, then the ticket shows status blocked, the blocker, its link and who can clear it.

**Decision:** Act, or stop at the blocker

**Inputs:** The permitted action

**Outputs:**

- A new checkpoint
- Possibly a blocked ticket

### J-002

**Goal:** A parent ticket is split into four subtasks worked in parallel, combined without silent loss, synced without unreported duplicates, and closed only on current evidence.

**Persona:** PER-004

**Trigger:** The coordinator decides a parent ticket needs parallel work.

**Golden thread:** no

**Objectives:** O-002, O-003, O-004

**Pain points:**

- **Pain:** A conflicting edit was settled by combine order, not by anyone
  - **Stage:** ST-009
  - **Need:** Show every same-field conflict with both values
- **Pain:** A race created a second ticket and I found it days later
  - **Stage:** ST-010
  - **Need:** Report duplicates in the same run
- **Pain:** The parent closed while a subtask was still open
  - **Stage:** ST-012
  - **Need:** Refuse a close while a subtask is open or lacks current evidence

**Needs:**

- Show every same-field conflict with both values
- Report duplicates in the same run
- Refuse a close while a subtask is open or lacks current evidence

**End state:** The parent is closed with every subtask closed on evidence for its revision, every same-field disagreement resolved by a named person, and one tracker ticket per item.

**Stages**

#### ST-007

**Name:** Coordinator delegates subtasks

**Actor:** Coordinator (PER-004)

**Steps:**

1. The coordinator creates four subtasks under the parent
2. Each subtask gets its own holder and its own checkpoint
3. The actor changes from the coordinator to the holding workers

**Acceptance:**

1. Given a parent ticket, when the coordinator delegates four subtasks, then each subtask names the parent, its holder and an empty checkpoint.

**Decision:** Which worker takes which subtask

**Inputs:** The parent ticket

**Outputs:** Four subtasks

#### ST-008

**Name:** Workers change their items in parallel

**Actor:** Holding worker (PER-002)

**Steps:**

1. Each worker changes its subtask, and sometimes the parent, at the same time as the others
2. Two workers may change the same field of the same item

**Acceptance:**

1. Given two workers changed different fields of the parent at the same time, when the coordinator combines their changes in either order, then both changes are present.

**Decision:** What to change in the items it holds

**Inputs:** Its subtask

**Outputs:** Changes not yet combined

#### ST-009

**Name:** Coordinator combines the work and sees conflicts

**Actor:** Coordinator (PER-004)

**Steps:**

1. The coordinator combines the four workers' changes; the actor changes from the workers to the coordinator
2. They see a conflict for every field given two different values
3. They choose a value, or ask the sponsor

**Acceptance:**

1. Given two workers gave one item two different titles, when the coordinator combines their changes in any order, then a conflict shows both titles and their authors, and neither is applied silently.

**Decision:** Which value wins a same-field conflict

**Inputs:** The four workers' changes

**Outputs:**

- Combined items
- A conflict list

#### ST-010

**Name:** Coordinator syncs to the tracker

**Actor:** Coordinator (PER-004)

**Steps:**

1. The coordinator syncs
2. The report names every replaced field and any duplicate ticket created by a race, with both links

**Acceptance:**

1. Given two sync runs that both create the same new item's ticket, when the run ends, then its report names both tickets and which one survives.

**Decision:** Sync as reported, or repair a duplicate first

**Inputs:** Combined items

**Outputs:**

- Tracker tickets
- A sync report

#### ST-011

**Name:** Reviewer checks each subtask's evidence at its revision

**Actor:** Reviewer (PER-005)

**Steps:**

1. The coordinator routes a review naming each subtask's revision; the actor changes to the reviewer
2. The reviewer sees evidence for each named revision, marked current or stale
3. The reviewer gives a verdict per revision
4. When the verdict accepts current evidence, the holder closes the subtask; the actor changes from the reviewer to the holder for that close, then to the sponsor

**Acceptance:**

1. Given a subtask whose evidence ran on an earlier revision, when the reviewer opens it, then that evidence is shown as stale.

**Decision:** Accept or reject the evidence for each revision

**Inputs:** Subtask revisions and evidence

**Outputs:** Verdicts per revision

**Handoff:** The holding worker, to close the subtask, then the sponsor for the parent close

#### ST-012

**Name:** Sponsor approves closing the parent

**Actor:** Sponsor (PER-003)

**Steps:**

1. The sponsor sees each subtask's state and verdict
2. The sponsor approves the close, or sends it back

**Acceptance:**

1. Given a parent with one subtask still open, when closing is requested, then the close is refused and the open subtask is named.
2. Given every subtask done with a verdict on its current revision, when the sponsor approves the close, then the parent closes with the sponsor's name and the date.

**Decision:** Approve closing the parent

**Inputs:** Subtask states and verdicts

**Outputs:** A closed parent, or a refusal naming what is missing

### J-003

**Goal:** The sponsor sees recent activity across tickets and records what to steer, without reading a transcript.

**Persona:** PER-003

**Trigger:** The sponsor sits down to review the board.

**Golden thread:** no

**Objectives:** O-005

**Pain points:**

- **Pain:** I cannot see what happened this week without reading transcripts
  - **Stage:** ST-013
  - **Need:** A recent activity view over the existing history

**Needs:** A recent activity view over the existing history

**End state:** The sponsor has reviewed the board's recent activity without a transcript and recorded what to steer on the tickets it concerns.

**Stages**

#### ST-013

**Name:** Sponsor reads recent activity

**Actor:** Sponsor (PER-003)

**Steps:**

1. The sponsor opens the recent activity view for the last 14 days
2. They see who picked up what, status and priority changes, handoffs and blockers, each linked to its ticket

**Acceptance:**

1. Given 3 handoffs in the last 14 days, when the sponsor opens the recent activity view, then all 3 appear with their tickets and workers.

**Decision:** What to steer next

**Inputs:** Ticket history

**Outputs:** A list of recent activity

**Handoff:** The sponsor, to record what to steer (ST-018)

#### ST-018

**Name:** Sponsor records what to steer

**Actor:** Sponsor (PER-003)

**Steps:**

1. The sponsor writes the steer on the ticket it concerns
2. The comment names the ticket

**Acceptance:**

1. Given the recent activity view, when the sponsor records a steer on a ticket, then that ticket shows the comment and who wrote it.

**Decision:** What to steer next

**Inputs:** A list of recent activity

**Outputs:** A steer recorded on a ticket

**Handoff:** The tracker reader, when a snapshot is published, to leave an annotation (J-004)

### J-004

**Goal:** Wiki feedback is answered, and no unresolved annotation is lost on a republish.

**Persona:** PER-006

**Trigger:** A new snapshot is published to the wiki.

**Golden thread:** no

**Objectives:** O-005

**Pain points:**

- **Pain:** My wiki feedback disappears at the next sync
  - **Stage:** ST-017
  - **Need:** Carry unresolved annotations across a republish

**Needs:** Carry unresolved annotations across a republish

**End state:** Every annotation is accepted, declined with a reason, or still visible on the latest snapshot.

**Stages**

#### ST-014

**Name:** A person annotates a wiki snapshot

**Actor:** Tracker reader (PER-006)

**Steps:**

1. The reader adds a note to a published plan or design page
2. The note is acknowledged with an identifier

**Acceptance:**

1. Given a published snapshot, when a reader adds a note, then the note is acknowledged with an identifier the reader can see.

**Decision:** What feedback to leave

**Inputs:** A wiki snapshot

**Outputs:** An acknowledged annotation

**Handoff:** The coordinator, to propose how to answer each annotation

#### ST-015

**Name:** Coordinator proposes a change from the annotations

**Actor:** Coordinator (PER-004)

**Steps:**

1. The coordinator turns each open annotation into a proposed change to the source document
2. Each proposed change names the annotation it answers

**Acceptance:**

1. Given 2 open annotations, when the coordinator proposes changes, then each proposed change names the annotation it answers.

**Decision:** How to answer each annotation

**Inputs:** Open annotations

**Outputs:** A proposed change

**Handoff:** The sponsor, to accept or decline each part

#### ST-016

**Name:** Sponsor reviews the proposed change

**Actor:** Sponsor (PER-003)

**Steps:**

1. The sponsor accepts or declines each part of the proposed change
2. An accepted part is applied to the source document; a declined part is not
3. A declined annotation records the reason

**Acceptance:**

1. Given a proposed change answering 2 annotations, when the sponsor declines one, then that annotation shows 'declined' and the reason.

**Decision:** Accept or decline each answer

**Inputs:** The proposed change

**Outputs:**

- Accepted and declined answers
- Accepted parts applied to the source

**Handoff:** The coordinator, to republish at a release the sponsor names as meaningful

#### ST-017

**Name:** The next meaningful release republishes the snapshot

**Actor:** Coordinator (PER-004)

**Steps:**

1. The coordinator republishes at a release the sponsor names as meaningful
2. The page shows the source version, revision and date
3. Unresolved annotations are still visible

**Acceptance:**

1. Given 1 unresolved annotation, when the snapshot is republished, then the annotation is still visible on the new snapshot.

**Decision:** Republish now, or wait for a meaningful release

**Inputs:** The accepted changes

**Outputs:** A new snapshot

<!-- /prd-forge:details -->
