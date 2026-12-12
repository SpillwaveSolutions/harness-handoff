---
id: harness-handoff-personas
kind: personas
schema: prd-forge/personas@1
title: Users and personas
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 4
order: 40
score: 86
blocking: 0
graded: 2026-12-12
personas:
  - id: PER-001
    name: >-
      Resuming worker: a coding-agent worker on the planning board that opens an in-progress ticket in a fresh session, with no transcript of the work before it
    short_name: ResumingWorker
    primary: true
    population: >-
      At least 4 worker identities seen on the board in Nov-Dec 2026; any of them can resume any ticket it is assigned.
    external: false
    problems: [P-001, P-005]
    basis: >-
      Observed on planning-board issues 96, 270 and 430; not researched beyond the board.
    context: >-
      Starts with the repository, the board ticket and the tracker; no memory of earlier sessions.
    goals:
      - >-
        Know exactly what I am picking up: which artifact, which revision
      - Do the one next thing that is mine to do
      - Stop cleanly, and say why, when something is not mine to decide
    pains:
      - "The handoff says 'PR #5' and I cannot tell which PR #5"
      - I cannot tell whether the checks I read about ran on this revision
      - I learn of a claim or gate only when the board refuses my action
    frequency: >-
      Once per session that starts on an in-progress ticket. Measured 2026-12-12 (Q-014): 187 handoff-marker comments on the planning board from 2026-11-14 through 2026-12-12 America/Chicago, 46.75 per week. The busiest day, 2026-11-25, named 11 distinct actors. Concurrent sessions were not measured.
    authority: >-
      May take the next permitted action on a ticket it holds the claim for; may not approve, merge, release, or reassign a claim.
  - id: PER-002
    name: >-
      Holding worker: the coding-agent worker that holds a ticket's claim, changes its items, and hands it off at the end of a session
    short_name: HoldingWorker
    primary: false
    population: The same worker identities as PER-001, at the other end of the handoff.
    external: false
    problems: [P-001, P-002]
    basis: Observed on planning-board issues 270 and 430.
    context: >-
      Ends a session mid-ticket because the session is ending, the work is blocked, or the coordinator reassigns it.
    goals:
      - Leave the ticket so the next worker can continue without me
      - Record what actually ran and what it showed
      - "Change my item without stepping on another worker's change"
    pains:
      - My status comment is lost in the thread or compacted away
      - "Another worker's edit replaced mine and nobody said so"
    frequency: >-
      Once per session that ends with the ticket still open. Same measured rate as PER-001 (Q-014): 46.75 handoff-marker comments per week, 2026-11-14 through 2026-12-12 America/Chicago.
    authority: >-
      Records the checkpoint and edits the items it holds; resolves a conflict on the Resume here section of a ticket it holds, where a text the sponsor wrote stands unless the sponsor agrees; may not mark an item done without evidence, or approve.
  - id: PER-003
    name: >-
      Sponsor: the owner of the backlog who approves plans, releases and closures and decides open questions (Richard Hightower on the planning board)
    short_name: Sponsor
    primary: false
    population: 1 per backlog.
    external: false
    problems: [P-005, P-006]
    basis: >-
      Stated in planning-board labels ('ready': Rick only) and issue 430.
    context: >-
      Reads the tracker and the wiki, not agent transcripts; steers by comment, label and edit.
    goals:
      - See progress in my usual tracker
      - Steer without reading a transcript
      - Approve only what was actually verified
    pains:
      - My edit in the tracker was replaced
      - I give the same wiki feedback every release
    frequency: Daily review of the board; approvals per release and per parent ticket.
    authority: >-
      Approves PRDs, releases, Ready status and the closing of parent tickets; reconciles claim mismatches through the board's claim process; may allow new work on a red baseline; alone decides whether a verdict or approval extends to a later revision; decides open questions and what to steer; may override any agent decision.
  - id: PER-004
    name: >-
      Coordinator: the chief-of-staff agent that files tickets, delegates subtasks, routes reviews, combines parallel work, merges branches and syncs to the tracker
    short_name: Coordinator
    primary: false
    population: 1 per board (codex/chief-of-staff on the planning board).
    external: false
    problems: [P-002, P-004]
    basis: Observed as the author of the audit comments on issue 430.
    context: Works across many tickets at once and combines what workers produce.
    goals:
      - Hand subtasks out and get them back without losing anything
      - Know at once when two workers disagree
      - Sync to the tracker without duplicates or silent overwrites
    pains:
      - A conflicting edit was resolved by order, not by anyone
      - A race created a second ticket and I found it days later
    frequency: Every delegation and every combine; several times a day on an active board.
    authority: >-
      Delegates subtasks, routes reviews, chooses the value in a same-field conflict (the sponsor may override), runs syncing, repairs duplicates and proposes answers to wiki annotations; may not approve, close a parent or reconcile a claim.
  - id: PER-005
    name: >-
      Reviewer: an independent agent or person, who did not write the work, asked to give a verdict on one pinned revision
    short_name: Reviewer
    primary: false
    population: 1 or more per review request; the board names them with reviewer labels.
    external: false
    problems: [P-005]
    basis: >-
      Planning-board review labels and the rule on PR 117 that a review must come from an agent that did not write the spec.
    context: Receives a review request naming an artifact and a revision.
    goals:
      - Review exactly the revision I was asked about
      - See which evidence belongs to that revision
    pains:
      - Evidence quoted to me came from an earlier revision
    frequency: Per review request.
    authority: Gives a verdict on one pinned revision; the verdict covers that revision only.
  - id: PER-006
    name: >-
      Tracker reader: a person who follows and edits the work in the team's tracker (GitHub Issues, Jira, Azure DevOps or Linear) without using the work log
    short_name: TrackerReader
    primary: false
    population: Unknown; every team member and client with tracker access.
    external: true
    problems: [P-003]
    basis: >-
      Issue 430: humans should see the work in their usual tracker and steer it.
    context: Sees the ticket body, including the Resume here section, and may edit it.
    goals:
      - Read where a ticket stands
      - Correct it in place when it is wrong
    pains:
      - My correction disappeared the next morning
    frequency: >-
      Varies; at least the sponsor's daily review. The tracker reader has no journey of their own: they correct a ticket at ST-003 and leave a wiki note at ST-014.
    authority: >-
      May edit a ticket's text in the tracker and annotate wiki pages; holds no approval rights.
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-objectives-metrics, kind: objectives-metrics, path: ./03-objectives-metrics.md, title: "Business objectives and success metrics" }
  next: { id: harness-handoff-journeys, kind: journeys, path: ./05-user-journeys.md, title: "User journeys" }
---

# Users and personas

Six personas. The primary persona is the resuming worker. Five are roles on the board; the tracker reader may be external.

| ID | Short name | Authority |
| --- | --- | --- |
| PER-001 | ResumingWorker | May take the next permitted action on a ticket it holds the claim for; may not approve, merge, release, or reassign a claim. |
| PER-002 | HoldingWorker | Records the checkpoint and edits the items it holds; resolves a conflict on the Resume here section of a ticket it holds, where a text the sponsor wrote stands unless the sponsor agrees; may not mark an item done without evidence, or approve. |
| PER-003 | Sponsor | Approves PRDs, releases, Ready status and the closing of parent tickets; reconciles claim mismatches through the board's claim process; may allow new work on a red baseline; alone decides whether a verdict or approval extends to a later revision; decides open questions and what to steer; may override any agent decision. |
| PER-004 | Coordinator | Delegates subtasks, routes reviews, chooses the value in a same-field conflict (the sponsor may override), runs syncing, repairs duplicates and proposes answers to wiki annotations; may not approve, close a parent or reconcile a claim. |
| PER-005 | Reviewer | Gives a verdict on one pinned revision; the verdict covers that revision only. |
| PER-006 | TrackerReader | May edit a ticket's text in the tracker and annotate wiki pages; holds no approval rights. |

## PER-001 — ResumingWorker

Starts with the repository, the board ticket and the tracker; no memory of earlier sessions.

## PER-002 — HoldingWorker

Ends a session mid-ticket because the session is ending, the work is blocked, or the coordinator reassigns it.

## PER-003 — Sponsor

Reads the tracker and the wiki, not agent transcripts; steers by comment, label and edit.

## PER-004 — Coordinator

Works across many tickets at once and combines what workers produce.

## PER-005 — Reviewer

Receives a review request naming an artifact and a revision.

## PER-006 — TrackerReader

Sees the ticket body, including the Resume here section, and may edit it.

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### PER-001

**Name:** Resuming worker: a coding-agent worker on the planning board that opens an in-progress ticket in a fresh session, with no transcript of the work before it

**Short name:** ResumingWorker

**Primary:** yes

**Population:** At least 4 worker identities seen on the board in Nov-Dec 2026; any of them can resume any ticket it is assigned.

**External:** no

**Problems:** P-001, P-005

**Basis:** Observed on planning-board issues 96, 270 and 430; not researched beyond the board.

**Context:** Starts with the repository, the board ticket and the tracker; no memory of earlier sessions.

**Goals:**

- Know exactly what I am picking up: which artifact, which revision
- Do the one next thing that is mine to do
- Stop cleanly, and say why, when something is not mine to decide

**Pains:**

- The handoff says 'PR #5' and I cannot tell which PR #5
- I cannot tell whether the checks I read about ran on this revision
- I learn of a claim or gate only when the board refuses my action

**Frequency:** Once per session that starts on an in-progress ticket. Measured 2026-12-12 (Q-014): 187 handoff-marker comments on the planning board from 2026-11-14 through 2026-12-12 America/Chicago, 46.75 per week. The busiest day, 2026-11-25, named 11 distinct actors. Concurrent sessions were not measured.

**Authority:** May take the next permitted action on a ticket it holds the claim for; may not approve, merge, release, or reassign a claim.

### PER-002

**Name:** Holding worker: the coding-agent worker that holds a ticket's claim, changes its items, and hands it off at the end of a session

**Short name:** HoldingWorker

**Primary:** no

**Population:** The same worker identities as PER-001, at the other end of the handoff.

**External:** no

**Problems:** P-001, P-002

**Basis:** Observed on planning-board issues 270 and 430.

**Context:** Ends a session mid-ticket because the session is ending, the work is blocked, or the coordinator reassigns it.

**Goals:**

- Leave the ticket so the next worker can continue without me
- Record what actually ran and what it showed
- Change my item without stepping on another worker's change

**Pains:**

- My status comment is lost in the thread or compacted away
- Another worker's edit replaced mine and nobody said so

**Frequency:** Once per session that ends with the ticket still open. Same measured rate as PER-001 (Q-014): 46.75 handoff-marker comments per week, 2026-11-14 through 2026-12-12 America/Chicago.

**Authority:** Records the checkpoint and edits the items it holds; resolves a conflict on the Resume here section of a ticket it holds, where a text the sponsor wrote stands unless the sponsor agrees; may not mark an item done without evidence, or approve.

### PER-003

**Name:** Sponsor: the owner of the backlog who approves plans, releases and closures and decides open questions (Richard Hightower on the planning board)

**Short name:** Sponsor

**Primary:** no

**Population:** 1 per backlog.

**External:** no

**Problems:** P-005, P-006

**Basis:** Stated in planning-board labels ('ready': Rick only) and issue 430.

**Context:** Reads the tracker and the wiki, not agent transcripts; steers by comment, label and edit.

**Goals:**

- See progress in my usual tracker
- Steer without reading a transcript
- Approve only what was actually verified

**Pains:**

- My edit in the tracker was replaced
- I give the same wiki feedback every release

**Frequency:** Daily review of the board; approvals per release and per parent ticket.

**Authority:** Approves PRDs, releases, Ready status and the closing of parent tickets; reconciles claim mismatches through the board's claim process; may allow new work on a red baseline; alone decides whether a verdict or approval extends to a later revision; decides open questions and what to steer; may override any agent decision.

### PER-004

**Name:** Coordinator: the chief-of-staff agent that files tickets, delegates subtasks, routes reviews, combines parallel work, merges branches and syncs to the tracker

**Short name:** Coordinator

**Primary:** no

**Population:** 1 per board (codex/chief-of-staff on the planning board).

**External:** no

**Problems:** P-002, P-004

**Basis:** Observed as the author of the audit comments on issue 430.

**Context:** Works across many tickets at once and combines what workers produce.

**Goals:**

- Hand subtasks out and get them back without losing anything
- Know at once when two workers disagree
- Sync to the tracker without duplicates or silent overwrites

**Pains:**

- A conflicting edit was resolved by order, not by anyone
- A race created a second ticket and I found it days later

**Frequency:** Every delegation and every combine; several times a day on an active board.

**Authority:** Delegates subtasks, routes reviews, chooses the value in a same-field conflict (the sponsor may override), runs syncing, repairs duplicates and proposes answers to wiki annotations; may not approve, close a parent or reconcile a claim.

### PER-005

**Name:** Reviewer: an independent agent or person, who did not write the work, asked to give a verdict on one pinned revision

**Short name:** Reviewer

**Primary:** no

**Population:** 1 or more per review request; the board names them with reviewer labels.

**External:** no

**Problems:** P-005

**Basis:** Planning-board review labels and the rule on PR 117 that a review must come from an agent that did not write the spec.

**Context:** Receives a review request naming an artifact and a revision.

**Goals:**

- Review exactly the revision I was asked about
- See which evidence belongs to that revision

**Pains:** Evidence quoted to me came from an earlier revision

**Frequency:** Per review request.

**Authority:** Gives a verdict on one pinned revision; the verdict covers that revision only.

### PER-006

**Name:** Tracker reader: a person who follows and edits the work in the team's tracker (GitHub Issues, Jira, Azure DevOps or Linear) without using the work log

**Short name:** TrackerReader

**Primary:** no

**Population:** Unknown; every team member and client with tracker access.

**External:** yes

**Problems:** P-003

**Basis:** Issue 430: humans should see the work in their usual tracker and steer it.

**Context:** Sees the ticket body, including the Resume here section, and may edit it.

**Goals:**

- Read where a ticket stands
- Correct it in place when it is wrong

**Pains:** My correction disappeared the next morning

**Frequency:** Varies; at least the sponsor's daily review. The tracker reader has no journey of their own: they correct a ticket at ST-003 and leave a wiki note at ST-014.

**Authority:** May edit a ticket's text in the tracker and annotate wiki pages; holds no approval rights.

<!-- /prd-forge:details -->
