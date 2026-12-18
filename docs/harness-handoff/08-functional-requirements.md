---
id: harness-handoff-functional-requirements
kind: functional-requirements
schema: prd-forge/functional-requirements@1
title: Functional requirements
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 7
order: 80
score: 84
blocking: 0
graded: 2026-12-12
requirements:
  - id: FR-001
    user: PER-002
    capability: Record a checkpoint on the ticket
    outcome: >-
      The next worker finds where the work stopped on the ticket itself, with one next action or one blocker.
    acceptance:
      - >-
        Given a ticket in progress, when the holding worker records a checkpoint with all required parts, then the ticket shows it with the time and the worker who wrote it.
      - >-
        Given a checkpoint naming two next actions, when the holding worker records it, then it is refused with 'name one next action or one blocker'.
      - >-
        Given an artifact named only by a short number such as 'PR #5', when the holding worker records it, then it is refused with 'give the full link'.
      - >-
        Given a checkpoint containing a credential or token, when the holding worker records it, then it is refused with 'remove the secret' and nothing is stored.
      - >-
        Given Rick has not named which checkpoint parts are required, when the holding worker records a checkpoint, then it is refused only for two next actions, a short artifact number, or a secret, and the question of required parts stays open.
    priority: must
    shown_in: report
    journey_stage: ST-001
    objective: O-001
  - id: FR-002
    user: PER-001
    capability: >-
      See each piece of evidence marked current or stale for the ticket's current revision
    outcome: The resuming worker sees which evidence is about the revision in front of it, and which is not.
    acceptance:
      - >-
        Given evidence recorded for revision 8996527e and a current revision a41c0d2, when the resuming worker reads the checkpoint, then that evidence is marked stale.
      - >-
        Given no evidence recorded, when the resuming worker reads the checkpoint, then it sees 'no evidence for this revision'.
    priority: must
    shown_in: report
    journey_stage: ST-005
    objective: O-004
  - id: FR-003
    user: PER-002
    capability: >-
      Sync the checkpoint to the tracker ticket as a Resume here section that people can read
    outcome: People see where the ticket stands in their usual tracker.
    acceptance:
      - >-
        Given a checkpoint, when the holding worker syncs, then the tracker ticket shows the same Resume here section.
      - >-
        Given the tracker cannot be reached, when the holding worker syncs, then the report says the ticket was not updated and the checkpoint the holding worker recorded is unchanged.
    priority: must
    shown_in: report
    journey_stage: ST-002
    objective: O-002
  - id: FR-004
    user: PER-002
    capability: >-
      See a conflict, with both texts and their authors, when the Resume here section was changed both in the tracker and by a worker since the last sync
    outcome: "No one's text is replaced without a report."
    acceptance:
      - >-
        Given the section was changed in the tracker at 09:10 and by the holding worker at 09:40, when the holding worker syncs, then it sees a conflict with both texts, their authors and times, and the tracker text is unchanged.
      - >-
        Given only the holding worker changed the section, when the holding worker syncs, then no conflict is shown and the tracker shows the worker's text.
    priority: must
    shown_in: report
    journey_stage: ST-002
    objective: O-002
  - id: FR-005
    user: PER-006
    capability: >-
      Have a correction made to the Resume here section in the tracker kept, so the next worker reads it
    outcome: >-
      A person's correction survives the next sync and reaches the resuming worker.
    acceptance:
      - >-
        The sponsor chose read-back on 2026-12-12: the worker reads the tracker text before it writes.
      - >-
        Given the next action was corrected in the tracker and no worker has changed it since the last sync, when the next sync runs, then the tracker still shows the correction and the resuming worker reads the correction.
      - >-
        Given the whole section is missing from the tracker, when the next sync runs, then a conflict is shown instead of the section being restored silently.
    priority: must
    shown_in: report
    journey_stage: ST-003
    objective: O-002
  - id: FR-006
    user: PER-002
    capability: >-
      Read, in every sync report, each tracker field about to be replaced, the ticket text and the Resume here section included, with its old and new value
    outcome: Every overwrite of a live ticket is visible before or as it happens.
    acceptance:
      - >-
        Given a sync that will change a ticket's text, when the holding worker asks what the sync would change, then the report names that ticket's text as changing with before and after, and nothing is changed.
      - >-
        Given a sync that changes nothing, when it runs, then the report says 'no fields replaced'.
    priority: must
    shown_in: report
    journey_stage: ST-002
    objective: O-002
  - id: FR-007
    user: PER-001
    capability: >-
      Open a ticket in a fresh session and read its checkpoint and the ticket's history, with no transcript, however long ago they were written and whatever housekeeping ran since
    outcome: The resuming worker starts from the ticket alone, and can still read the earlier checkpoints.
    acceptance:
      - >-
        Given a checkpoint written 20 days ago, when the resuming worker opens the ticket, then the checkpoint is shown unchanged.
      - >-
        Given the Resume here section was corrected in the tracker and synced back, when the resuming worker opens the ticket, then it sees the corrected text.
      - >-
        Given a ticket with no checkpoint, when the resuming worker opens it, then it sees 'no checkpoint: ask the coordinator' and no next action is invented.
      - >-
        Given earlier checkpoints kept in the ticket's history, when compaction has folded the open log down to the current snapshot, then the resuming worker still sees the current checkpoint and those earlier checkpoints. Folded-away event lines need not still be present. A closed ticket's last snapshot, including its last checkpoint, is kept and never deleted (C-004); an older snapshot of that same closed ticket may be replaced by the newest.
    priority: must
    shown_in: report
    journey_stage: ST-004
    objective: O-001
  - id: FR-008
    user: PER-001
    capability: >-
      Re-run the recorded smoke check at the recorded baseline revision and see whether the baseline is green or red
    outcome: The resuming worker sees whether the baseline is green or red before building on it.
    acceptance:
      - >-
        Given a recorded smoke check that passes, when the resuming worker re-runs it, then it sees 'baseline green' and the revision.
      - >-
        Given a recorded smoke check that fails, when the resuming worker re-runs it, then it sees 'baseline red: stop new work' and the failing check.
    priority: must
    shown_in: report
    journey_stage: ST-004
    objective: O-001
  - id: FR-009
    user: PER-001
    capability: >-
      See each pending gate and any claim mismatch, with a link to its authoritative record, from the copy the last sync brought back
    outcome: >-
      The resuming worker sees the gate or claim that would stop it, and when that copy was brought back, before it acts.
    acceptance:
      - >-
        Given the claim is held under another worker identity, when the resuming worker reads the checkpoint, then it sees 'claim mismatch', both identities and the link to the claim record.
      - >-
        Given a review of a41c0d2 is pending, when the resuming worker reads the checkpoint, then it sees 'gate pending: review of a41c0d2' with its link.
      - >-
        Given the claim, the pending gates and the current revision were last brought back at 09:45, when the resuming worker reads the checkpoint with no network, then those three are the copies from that sync and it sees 'as of 09:45' beside them.
      - >-
        Given the copy's time is shown and Rick has not set a freshness limit, when the resuming worker reads the checkpoint offline, then the product shows the copy and its time and does not decide whether that age is too old (Q-017).
    priority: must
    shown_in: report
    journey_stage: ST-005
    objective: O-001
  - id: FR-010
    user: PER-001
    capability: >-
      See every verdict and approval with the revision it covers, and never as covering a later revision
    outcome: The resuming worker sees which revision a verdict or approval covers, and that it does not cover a later one.
    acceptance:
      - >-
        Given a passing verdict on 8996527e and a current revision a41c0d2, when the resuming worker reads the checkpoint, then it sees 'verdict at 8996527e; a41c0d2 not reviewed'.
      - >-
        Given the sponsor's approval of a41c0d2 and a current revision a41c0d2, when the resuming worker reads the checkpoint, then it sees 'approved by the sponsor at a41c0d2'.
      - >-
        Given a verdict recorded with no revision, when the resuming worker reads the checkpoint, then it sees 'verdict: revision unknown' and the verdict covers nothing.
    priority: must
    shown_in: report
    journey_stage: ST-005
    objective: O-004
  - id: FR-011
    user: PER-001
    capability: >-
      Record a new checkpoint after a permitted action, keeping the earlier one in the ticket's history
    outcome: The next worker starts from the latest state, and the trail stays.
    acceptance:
      - >-
        Given a permitted action completed, when the resuming worker records a new checkpoint, then the ticket shows it and the earlier checkpoint is in the ticket's history.
      - >-
        Given the resuming worker does not hold the claim, when it tries to record a next action, then it is refused with 'claim held by' and the holder, and it is told it may record a blocker instead.
    priority: must
    shown_in: conversation
    journey_stage: ST-006
    objective: O-001
  - id: FR-012
    user: PER-001
    capability: >-
      Stop at a blocker by recording it, its link, and who can clear it, whether or not the worker holds the claim
    outcome: A stop is as clear to the next reader as a step forward.
    acceptance:
      - >-
        Given a claim mismatch, when the resuming worker records the blocker, then the ticket shows status blocked, the blocker text, its link and who can clear it.
      - >-
        Given a blocker with no link, when the resuming worker records it, then it is refused with 'link the authoritative record'.
    priority: must
    shown_in: report
    journey_stage: ST-006
    objective: O-001
  - id: FR-013
    user: PER-004
    capability: >-
      Delegate subtasks under a parent, each with its own holder and its own checkpoint
    outcome: Parallel work starts with every subtask traceable to its parent and holder.
    acceptance:
      - >-
        Given a parent ticket, when the coordinator delegates four subtasks, then each names the parent, its holder and an empty checkpoint.
      - >-
        Given a holder name that matches no known worker, when the coordinator delegates, then it is refused and the name is shown.
    priority: should
    shown_in: conversation
    journey_stage: ST-007
    objective: O-002
  - id: FR-014
    user: PER-002
    capability: >-
      Change different fields of the same item in parallel with other workers, and have every change kept whatever order the work is combined in
    outcome: >-
      The coordinator sees every worker's change to the item after combining, with who made each.
    acceptance:
      - >-
        Given worker 1 has changed the parent's priority and worker 2 its title, when the coordinator combines their changes in either order, then the coordinator is told both changes are present and who made each.
      - >-
        Given one worker's changes cannot be read, when the coordinator combines the work, then the coordinator is told which worker's changes are missing and nothing is combined.
    priority: should
    shown_in: conversation
    journey_stage: ST-008
    objective: O-002
  - id: FR-015
    user: PER-004
    capability: >-
      See a conflict, listing both values, their authors and when each was made, whenever parallel work gives one field two different values
    outcome: "No worker's value is lost to combine order."
    acceptance:
      - >-
        Given two of four workers gave the parent two different titles, when the coordinator combines the four workers' changes in any of the 24 combine orders, then a conflict shows both titles and neither is applied silently.
      - >-
        Given two workers set the same field to the same value, when their changes are combined, then no conflict is shown.
    priority: should
    shown_in: report
    journey_stage: ST-009
    objective: O-002
  - id: FR-016
    user: PER-004
    capability: >-
      Resolve a same-field conflict by choosing a value and recording who chose it and why
    outcome: Every disagreement ends with a named decision a reader can find.
    acceptance:
      - >-
        Given an open conflict, when the coordinator chooses a value with a reason, then the item shows the value and the conflict shows resolved, by whom and why.
      - >-
        Given a choice with no reason, when the coordinator records it, then it is refused with 'give a reason'.
    priority: should
    shown_in: conversation
    journey_stage: ST-009
    objective: O-002
  - id: FR-017
    user: PER-004
    capability: >-
      Have a change made long ago to an item that is still open reach that item when the work is combined
    outcome: >-
      The coordinator sees the late change on the open item, with who made it.
    acceptance:
      - >-
        Given a change made 3 weeks ago to an item that is still open, when the coordinator combines that work, then the item shows the change and who made it.
      - >-
        Given compaction has folded that open item to its current snapshot, when the coordinator combines the late change, then the change is still visible on the item (C-004, NFR-004).
    priority: should
    shown_in: report
    journey_stage: ST-009
    objective: O-002
  - id: FR-018
    user: PER-004
    capability: >-
      Read, in the same sync run, any duplicate tracker ticket a race created, with both links and which one is proposed to survive
    outcome: Duplicates are caught the day they happen.
    acceptance:
      - >-
        Given two sync runs both created a ticket for one item, when the second run ends, then its report names both tickets and the proposed survivor.
      - >-
        Given the tracker cannot list tickets during the run, when it ends, then the report says duplicates could not be checked.
    priority: should
    shown_in: report
    journey_stage: ST-010
    objective: O-003
  - id: FR-019
    user: PER-005
    capability: >-
      See, for each subtask under review, the evidence for the revision named in the review request, marked current or stale
    outcome: The verdict is about exactly the revision under review.
    acceptance:
      - >-
        Given a review request for revision a41c0d2 and evidence from 8996527e, when the reviewer opens the subtask, then that evidence is marked stale.
      - >-
        Given no evidence for the requested revision, when the reviewer opens the subtask, then it sees 'no evidence for a41c0d2'.
    priority: should
    shown_in: report
    journey_stage: ST-011
    objective: O-004
  - id: FR-020
    user: PER-003
    capability: >-
      See, before approving a parent's close, each subtask's state, its verdict and whether its evidence is current
    outcome: The sponsor approves a close knowing the state of every part.
    acceptance:
      - >-
        Given a parent with four subtasks, when the sponsor reviews the close, then each subtask shows its state, its verdict with the revision it covers, and current or stale evidence.
      - >-
        Given a subtask with no verdict, when the sponsor reviews the close, then it shows 'no verdict'.
    priority: should
    shown_in: report
    journey_stage: ST-012
    objective: O-004
  - id: FR-021
    user: PER-003
    capability: >-
      See recent activity across tickets for a chosen window, 14 days by default: who picked up what, status and priority changes, handoffs and blockers, each linked to its ticket
    outcome: The sponsor catches up without reading transcripts.
    acceptance:
      - >-
        Given 3 handoffs in the last 14 days, when the sponsor asks for recent activity, then all 3 appear with their tickets and workers.
      - >-
        Given no activity in the window, when the sponsor asks for recent activity, then it shows 'no handoffs, status changes or blockers in the last 14 days'.
    priority: should
    shown_in: report
    journey_stage: ST-013
    objective: O-005
  - id: FR-022
    user: PER-006
    capability: >-
      Leave a note on a published snapshot of a plan or design and receive an acknowledgement with an identifier
    outcome: Feedback given on the page is recorded where it was given.
    acceptance:
      - >-
        Given a published snapshot, when the reader adds a note, then the note is acknowledged with an identifier.
      - >-
        Given a note on a snapshot that has since been replaced, when the reader adds it, then the reader is told which newer snapshot exists.
    priority: should
    shown_in: conversation
    journey_stage: ST-014
    objective: O-005
  - id: FR-023
    user: PER-004
    capability: >-
      Turn open annotations into a proposed change to the source document, each part naming the annotation it answers
    outcome: Feedback becomes a reviewable change.
    acceptance:
      - >-
        Given 2 open annotations, when the coordinator proposes changes, then each part names its annotation.
      - >-
        Given an annotation that needs a decision rather than an edit, when the coordinator proposes changes, then it becomes an open question naming the annotation.
    priority: should
    shown_in: conversation
    journey_stage: ST-015
    objective: O-005
  - id: FR-024
    user: PER-003
    capability: >-
      Accept or decline each part of a proposed change, giving a reason for each decline
    outcome: Each annotation gets an answer.
    acceptance:
      - >-
        Given a proposed change answering 2 annotations, when the sponsor declines one with a reason, then that annotation shows 'declined' and the reason.
      - >-
        Given a decline with no reason, when the sponsor records it, then it is refused with 'give a reason'.
    priority: should
    shown_in: conversation
    journey_stage: ST-016
    objective: O-005
  - id: FR-025
    user: PER-003
    capability: Read a republished snapshot that shows every annotation still unresolved
    outcome: No feedback is lost by publishing again.
    acceptance:
      - >-
        Given 1 unresolved annotation, when the snapshot is republished, then the annotation is visible on the new snapshot.
      - >-
        Given an annotation whose paragraph was rewritten, when the snapshot is republished, then it appears in a 'notes whose text moved' list.
    priority: should
    shown_in: report
    journey_stage: ST-017
    objective: O-005
  - id: FR-026
    user: PER-002
    capability: >-
      Resolve a conflict on the Resume here section by choosing which text stands, and giving a reason
    outcome: Every Resume here conflict ends in a named choice the next reader can find.
    acceptance:
      - >-
        Given a conflict between the sponsor's text and the holding worker's, when the holding worker resolves it, then the sponsor's text stands and the sync report records who chose and why.
      - >-
        Given a resolution with no reason, when the holding worker records it, then it is refused with 'give a reason'.
    priority: must
    shown_in: conversation
    journey_stage: ST-002
    objective: O-002
  - id: FR-029
    user: PER-001
    capability: See whether the next action is permitted before acting
    outcome: >-
      The resuming worker sees a permitted or not-permitted next action before it acts.
    acceptance:
      - >-
        Given a green baseline, current evidence, every prerequisite done, no pending gate and a matching claim, when the resuming worker reads the checkpoint, then the next action is shown as permitted.
      - >-
        Given a pending gate or a claim mismatch, when the resuming worker reads the checkpoint, then the next action is shown as not permitted.
    priority: must
    shown_in: report
    journey_stage: ST-005
    objective: O-001
  - id: FR-030
    user: PER-002
    capability: Keep the Resume here text that was not chosen, as a note on the ticket
    outcome: Neither text from a Resume here conflict is lost.
    acceptance:
      - >-
        Given a resolved Resume here conflict, when the next reader opens the ticket, then the text that was not chosen is still visible as a note, with who wrote it.
      - >-
        Given a resolution that drops the other text, when the holding worker records it, then it is refused with 'keep the other text as a note'.
    priority: must
    shown_in: report
    journey_stage: ST-002
    objective: O-002
  - id: FR-031
    user: PER-004
    capability: >-
      Have a change made long ago to an item that has since closed come to the coordinator as a decision, and not be applied
    outcome: >-
      The coordinator sees the late change as a decision naming the item, the change and its author; the closed item is unchanged.
    acceptance:
      - >-
        Given a change made 3 weeks ago to an item closed since, when the coordinator combines that work, then the change is not applied and the coordinator sees it as a decision naming the item, the change and its author.
      - >-
        Given that closed item's last snapshot is in the archive, when the coordinator reads the decision, then the last checkpoint on that snapshot is still there (C-004).
    priority: should
    shown_in: report
    journey_stage: ST-009
    objective: O-002
  - id: FR-032
    user: PER-002
    capability: >-
      Be asked, when a session ends, for a checkpoint on every ticket still in progress that the session changed
    outcome: >-
      A ticket cannot go quiet without the coordinator seeing that its checkpoint is missing.
    acceptance:
      - >-
        Given a session that changed a ticket still in progress and recorded no checkpoint, when the session ends, then the ticket shows 'no checkpoint' and the coordinator is told.
      - >-
        Given a checkpoint recorded in that session, when the session ends, then the check says the ticket has a checkpoint and does not ask again.
    priority: must
    shown_in: report
    journey_stage: ST-001
    objective: O-001
  - id: FR-027
    user: PER-001
    capability: >-
      See whether each prerequisite of the ticket is done, including prerequisites closed long ago
    outcome: The resuming worker sees whether each prerequisite is done, and sees the next action as not permitted while one is unfinished.
    acceptance:
      - >-
        Given a prerequisite closed 30 days ago, when the resuming worker reads the checkpoint, then it sees the prerequisite as done and the next action as dependency-ready.
      - >-
        Given one prerequisite still in progress, when the resuming worker reads the checkpoint, then it sees 'waiting on' that prerequisite with its link, and the next action is shown as not permitted.
    priority: must
    shown_in: report
    journey_stage: ST-005
    objective: O-001
  - id: FR-028
    user: PER-003
    capability: >-
      Have a parent's close refused while any subtask is open or rests on stale evidence
    outcome: A parent closes only when its parts are done on current evidence.
    acceptance:
      - >-
        Given a parent with one subtask in progress, when closing is requested, then the close is refused and that subtask is named.
      - >-
        Given all subtasks done but one verdict covers an older revision, when closing is requested, then the close is refused and that subtask is named as stale.
      - >-
        Given all subtasks done with verdicts for their current revisions, when the sponsor approves, then the parent closes and the approval names the sponsor and the date.
    priority: should
    shown_in: report
    journey_stage: ST-012
    objective: O-004
  - id: FR-033
    user: PER-001
    capability: >-
      See which version each workflow import resolved to, and which gates applied, so evidence for one blueprint is never read as covering another
    outcome: >-
      The resuming worker never acts on an approval or a benchmark from a blueprint the workflow no longer resolves to.
    acceptance:
      - >-
        Given a checkpoint recorded while an import resolved to blueprint A, when the resuming worker reads it while the same version range resolves to blueprint B, then the checkpoint still names the next step, the evidence recorded for A is shown as not covering B, and the next action is shown as not permitted.
      - >-
        Given a checkpoint with no workflow imports, when the resuming worker reads it, then it reads exactly as before.
    priority: must
    shown_in: report
    journey_stage: ST-005
    objective: O-001
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-scope, kind: scope, path: ./07-scope.md, title: "Scope" }
  next: { id: harness-handoff-wireframes, kind: wireframes, path: ./08-wireframes.md, title: "Wireframes" }
  related:
    - { id: harness-handoff-journeys, kind: journeys, path: ./05-user-journeys.md, title: "User journeys" }
    - { id: harness-handoff-wireframes, kind: wireframes, path: ./08-wireframes.md, title: "Wireframes" }
    - { id: harness-handoff-scope, kind: scope, path: ./07-scope.md, title: "Scope" }
---

# Functional requirements

18 `must` requirements for release 1 and 15 `should` requirements for releases 2 and 3. Each is written as a persona's capability with Given/When/Then acceptance, including a failure case. Requirements shown in conversation carry a sample exchange. FR-029, FR-030 and FR-032 are the release 1 splits and the session-end check. FR-031 is the closed-item half of the old FR-017. FR-033 records what a workflow import resolved to (planning-board #430, 2026-12-15 comment; harness-handoff #156). Which checkpoint parts FR-001 requires is waiting on Rick.

| ID | User | Priority | Stage | Shown in |
| --- | --- | --- | --- | --- |
| FR-001 | PER-002 HoldingWorker | must | ST-001 | report |
| FR-002 | PER-001 ResumingWorker | must | ST-005 | report |
| FR-003 | PER-002 HoldingWorker | must | ST-002 | report |
| FR-004 | PER-002 HoldingWorker | must | ST-002 | report |
| FR-005 | PER-006 TrackerReader | must | ST-003 | report |
| FR-006 | PER-002 HoldingWorker | must | ST-002 | report |
| FR-007 | PER-001 ResumingWorker | must | ST-004 | report |
| FR-008 | PER-001 ResumingWorker | must | ST-004 | report |
| FR-009 | PER-001 ResumingWorker | must | ST-005 | report |
| FR-010 | PER-001 ResumingWorker | must | ST-005 | report |
| FR-011 | PER-001 ResumingWorker | must | ST-006 | conversation |
| FR-012 | PER-001 ResumingWorker | must | ST-006 | report |
| FR-013 | PER-004 Coordinator | should | ST-007 | conversation |
| FR-014 | PER-002 HoldingWorker | should | ST-008 | conversation |
| FR-015 | PER-004 Coordinator | should | ST-009 | report |
| FR-016 | PER-004 Coordinator | should | ST-009 | conversation |
| FR-017 | PER-004 Coordinator | should | ST-009 | report |
| FR-018 | PER-004 Coordinator | should | ST-010 | report |
| FR-019 | PER-005 Reviewer | should | ST-011 | report |
| FR-020 | PER-003 Sponsor | should | ST-012 | report |
| FR-021 | PER-003 Sponsor | should | ST-013 | report |
| FR-022 | PER-006 TrackerReader | should | ST-014 | conversation |
| FR-023 | PER-004 Coordinator | should | ST-015 | conversation |
| FR-024 | PER-003 Sponsor | should | ST-016 | conversation |
| FR-025 | PER-003 Sponsor | should | ST-017 | report |
| FR-026 | PER-002 HoldingWorker | must | ST-002 | conversation |
| FR-027 | PER-001 ResumingWorker | must | ST-005 | report |
| FR-028 | PER-003 Sponsor | should | ST-012 | report |
| FR-029 | PER-001 ResumingWorker | must | ST-005 | report |
| FR-030 | PER-002 HoldingWorker | must | ST-002 | report |
| FR-031 | PER-004 Coordinator | should | ST-009 | report |
| FR-032 | PER-002 HoldingWorker | must | ST-001 | report |
| FR-033 | PER-001 ResumingWorker | must | ST-005 | report |

## FR-001 — Record a checkpoint on the ticket

A HoldingWorker can record a checkpoint on the ticket, so that the next worker finds where the work stopped on the ticket itself, with one next action or one blocker.

## FR-002 — See each piece of evidence marked current or stale for the ticket's …

A ResumingWorker can see each piece of evidence marked current or stale for the ticket's current revision, so that the resuming worker trusts only evidence about the revision in front of it.

## FR-003 — Sync the checkpoint to the tracker ticket as a Resume here section …

A HoldingWorker can sync the checkpoint to the tracker ticket as a Resume here section that people can read, so that people see where the ticket stands in their usual tracker.

## FR-004 — See a conflict, with both texts and their authors, when the Resume …

A HoldingWorker can see a conflict, with both texts and their authors, when the Resume here section was changed both in the tracker and by a worker since the last sync, so that no one's text is replaced without a report.

## FR-005 — Have a correction made to the Resume here section in the tracker …

A TrackerReader can have a correction made to the Resume here section in the tracker kept, so the next worker reads it, so that a person's correction survives the next sync and reaches the resuming worker.

## FR-006 — Read, in every sync report, each tracker field about to be replaced, …

A HoldingWorker can read, in every sync report, each tracker field about to be replaced, the ticket text and the Resume here section included, with its old and new value, so that every overwrite of a live ticket is visible before or as it happens.

## FR-007 — Open a ticket in a fresh session and read its checkpoint with no …

A ResumingWorker can open a ticket in a fresh session and read its checkpoint and the ticket's history, with no transcript, so that the resuming worker starts from the ticket alone and can still read the earlier checkpoints. Compaction keeps those checkpoints on the current snapshot. A closed ticket's last snapshot is never deleted (C-004).

## FR-008 — Re-run the recorded smoke check at the recorded baseline revision and …

A ResumingWorker can re-run the recorded smoke check at the recorded baseline revision and see whether the baseline is green or red.

## FR-009 — See each pending gate and any claim mismatch, with a link to its …

A ResumingWorker can see each pending gate and any claim mismatch, with a link to its authoritative record, from the copy the last sync brought back, with that sync's time. Whether the next action is permitted is FR-029. How stale the copy may be is open (Q-017): any age with the time shown, or no older than a limit Rick sets. No choice is made here.

## FR-010 — See every verdict and approval with the revision it covers, and never …

A ResumingWorker can see every verdict and approval with the revision it covers, and sees that it does not cover a later revision.

## FR-011 — Record a new checkpoint after a permitted action, keeping the earlier …

A ResumingWorker can record a new checkpoint after a permitted action, keeping the earlier one in the ticket's history, so that the next worker starts from the latest state, and the trail stays.

Sample exchange:

> Worker: Record checkpoint: review routed to worker1_elon at a41c0d2; next: await verdict.  
> Product: Recorded. Earlier checkpoint of 2026-12-10 12:17 kept in the ticket's history.  

## FR-012 — Stop at a blocker by recording it, its link, and who can clear it, …

A ResumingWorker can stop at a blocker by recording it, its link, and who can clear it, whether or not the worker holds the claim, so that a stop is as clear to the next reader as a step forward.

## FR-013 — Delegate subtasks under a parent, each with its own holder and its …

A Coordinator can delegate subtasks under a parent, each with its own holder and its own checkpoint, so that parallel work starts with every subtask traceable to its parent and holder.

Sample exchange:

> Coordinator: Delegate 4 subtasks of 'Ship resume check' to worker1, worker2, worker3, worker4.  
> Product: Delegated. Each subtask names its parent, its holder and an empty checkpoint.  

## FR-014 — Change different fields of the same item in parallel with other …

A HoldingWorker can change different fields of the same item in parallel with other workers, and have every change kept whatever order the work is combined in, so that the coordinator sees every worker's change to the item after combining, with who made each.

Sample exchange:

> Coordinator: Combine the four workers' changes for 'Ship resume check'.  
> Product: Combined. Parent: priority P1 (worker1), title 'Ship cold-start fixture' (worker2). Subtasks: 4 changes. No conflicts.  

## FR-015 — See a conflict, listing both values, their authors and when each was …

A Coordinator can see a conflict, listing both values, their authors and when each was made, whenever parallel work gives one field two different values, so that no worker's value is lost to combine order.

## FR-016 — Resolve a same-field conflict by choosing a value and recording who …

A Coordinator can resolve a same-field conflict by choosing a value and recording who chose it and why, so that every disagreement ends with a named decision a reader can find.

Sample exchange:

> Coordinator: Resolve title conflict on 'Ship resume check': keep 'Ship resume check', because the plan uses it.  
> Product: Resolved by the coordinator; reason recorded. The other value is kept in the conflict's history.  

## FR-017 — Have a change made long ago to an item reach that item when the work …

A Coordinator can have a change made long ago to an open item reach that item when the work is combined. A late change to an item that has since closed is FR-031: it is a decision, and it is not applied.

## FR-018 — Read, in the same sync run, any duplicate tracker ticket a race …

A Coordinator can read, in the same sync run, any duplicate tracker ticket a race created, with both links and which one is proposed to survive, so that duplicates are caught the day they happen.

## FR-019 — See, for each subtask under review, the evidence for the revision …

A Reviewer can see, for each subtask under review, the evidence for the revision named in the review request, marked current or stale, so that the verdict is about exactly the revision under review.

## FR-020 — See, before approving a parent's close, each subtask's state, its …

A Sponsor can see, before approving a parent's close, each subtask's state, its verdict and whether its evidence is current, so that the sponsor approves a close knowing the state of every part.

## FR-021 — See recent activity across tickets for a chosen window, 14 days by …

A Sponsor can see recent activity across tickets for a chosen window, 14 days by default: who picked up what, status and priority changes, handoffs and blockers, each linked to its ticket, so that the sponsor catches up without reading transcripts.

## FR-022 — Leave a note on a published snapshot of a plan or design and receive …

A TrackerReader can leave a note on a published snapshot of a plan or design and receive an acknowledgement with an identifier, so that feedback given on the page is recorded where it was given.

Sample exchange:

> Reader: Note on paragraph 3: name the smoke check.  
> Product: Noted as N-004 on design v0.3.0 at 5e1f2ab.  

## FR-023 — Turn open annotations into a proposed change to the source document, …

A Coordinator can turn open annotations into a proposed change to the source document, each part naming the annotation it answers, so that feedback becomes a reviewable change.

Sample exchange:

> Coordinator: Propose changes for open notes N-004 and N-005.  
> Product: Proposal ready: part 1 answers N-004 with an edit; N-005 needs a decision and is now an open question.  

## FR-024 — Accept or decline each part of a proposed change, giving a reason for …

A Sponsor can accept or decline each part of a proposed change, giving a reason for each decline, so that each annotation gets an answer.

Sample exchange:

> Sponsor: Accept part 1. Decline part 2: out of scope for 0.3.  
> Product: Part 1 accepted. N-005 declined with your reason.  

## FR-025 — Read a republished snapshot that shows every annotation still …

A Sponsor can read a republished snapshot that shows every annotation still unresolved, so that no feedback is lost by publishing again.

## FR-026 — Resolve a conflict on the Resume here section by choosing which text …

A HoldingWorker can resolve a conflict on the Resume here section by choosing which text stands and giving a reason. Keeping the other text is FR-030.

Sample exchange:

> Worker: Resolve the Resume here conflict on ticket 270: keep Rick's text, add mine as a note, because Rick is deciding Q-003.  
> Product: Rick's text stands; your text is a note; the sync report records you chose and why.  

## FR-027 — See whether each prerequisite of the ticket is done, including …

A ResumingWorker can see whether each prerequisite of the ticket is done, including prerequisites closed long ago, so that the resuming worker never starts work whose prerequisites are unfinished.

## FR-028 — Have a parent's close refused while any subtask is open or rests on …

A Sponsor can have a parent's close refused while any subtask is open or rests on stale evidence, so that a parent closes only when its parts are done on current evidence.

## FR-029 — See whether the next action is permitted before acting

A ResumingWorker sees the next action as permitted or not permitted before acting.

## FR-030 — Keep the Resume here text that was not chosen, as a note

A HoldingWorker keeps the text that was not chosen, as a note. Neither text is lost.

## FR-031 — A late change to a closed item is a decision, and is not applied

A Coordinator sees a late change to a closed item as a decision. The closed item is unchanged, and its last checkpoint stays (C-004).

## FR-032 — Ask for a checkpoint when a session ends

When a session ends, a HoldingWorker is asked for a checkpoint on every ticket still in progress that the session changed. If none was recorded, the ticket shows 'no checkpoint' and the coordinator is told. This is the session-end check R-001 relies on.

Which checkpoint parts FR-001 requires is waiting on Rick.

## FR-033 — See what each workflow import resolved to

A ResumingWorker sees which version or digest each imported worker or blueprint resolved to when the checkpoint was recorded, and which gates applied. When an import resolves differently on resume, the evidence and verdicts recorded for the old resolution do not cover the new one, and the next action is not permitted. The product resolves nothing itself (OUT-003). Rick confirmed the not-permitted rule on 2026-12-17.

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### FR-001

**Capability:** Record a checkpoint on the ticket

**User:** PER-002

**Outcome:** The next worker finds where the work stopped on the ticket itself, with one next action or one blocker.

**Acceptance:**

1. Given a ticket in progress, when the holding worker records a checkpoint with all required parts, then the ticket shows it with the time and the worker who wrote it.
2. Given a checkpoint naming two next actions, when the holding worker records it, then it is refused with 'name one next action or one blocker'.
3. Given an artifact named only by a short number such as 'PR #5', when the holding worker records it, then it is refused with 'give the full link'.
4. Given a checkpoint containing a credential or token, when the holding worker records it, then it is refused with 'remove the secret' and nothing is stored.
5. Given Rick has not named which checkpoint parts are required, when the holding worker records a checkpoint, then it is refused only for two next actions, a short artifact number, or a secret, and the question of required parts stays open.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-001

**Objective:** O-001

### FR-002

**Capability:** See each piece of evidence marked current or stale for the ticket's current revision

**User:** PER-001

**Outcome:** The resuming worker sees which evidence is about the revision in front of it, and which is not.

**Acceptance:**

1. Given evidence recorded for revision 8996527e and a current revision a41c0d2, when the resuming worker reads the checkpoint, then that evidence is marked stale.
2. Given no evidence recorded, when the resuming worker reads the checkpoint, then it sees 'no evidence for this revision'.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-005

**Objective:** O-004

### FR-003

**Capability:** Sync the checkpoint to the tracker ticket as a Resume here section that people can read

**User:** PER-002

**Outcome:** People see where the ticket stands in their usual tracker.

**Acceptance:**

1. Given a checkpoint, when the holding worker syncs, then the tracker ticket shows the same Resume here section.
2. Given the tracker cannot be reached, when the holding worker syncs, then the report says the ticket was not updated and the checkpoint the holding worker recorded is unchanged.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-002

**Objective:** O-002

### FR-004

**Capability:** See a conflict, with both texts and their authors, when the Resume here section was changed both in the tracker and by a worker since the last sync

**User:** PER-002

**Outcome:** No one's text is replaced without a report.

**Acceptance:**

1. Given the section was changed in the tracker at 09:10 and by the holding worker at 09:40, when the holding worker syncs, then it sees a conflict with both texts, their authors and times, and the tracker text is unchanged.
2. Given only the holding worker changed the section, when the holding worker syncs, then no conflict is shown and the tracker shows the worker's text.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-002

**Objective:** O-002

### FR-005

**Capability:** Have a correction made to the Resume here section in the tracker kept, so the next worker reads it

**User:** PER-006

**Outcome:** A person's correction survives the next sync and reaches the resuming worker.

**Acceptance:**

The sponsor chose read-back on 2026-12-12: the worker reads the tracker text before it writes.

1. Given the next action was corrected in the tracker and no worker has changed it since the last sync, when the next sync runs, then the tracker still shows the correction and the resuming worker reads the correction.
2. Given the whole section is missing from the tracker, when the next sync runs, then a conflict is shown instead of the section being restored silently.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-003

**Objective:** O-002

### FR-006

**Capability:** Read, in every sync report, each tracker field about to be replaced, the ticket text and the Resume here section included, with its old and new value

**User:** PER-002

**Outcome:** Every overwrite of a live ticket is visible before or as it happens.

**Acceptance:**

1. Given a sync that will change a ticket's text, when the holding worker asks what the sync would change, then the report names that ticket's text as changing with before and after, and nothing is changed.
2. Given a sync that changes nothing, when it runs, then the report says 'no fields replaced'.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-002

**Objective:** O-002

### FR-007

**Capability:** Open a ticket in a fresh session and read its checkpoint and the ticket's history, with no transcript, however long ago they were written and whatever housekeeping ran since

**User:** PER-001

**Outcome:** The resuming worker starts from the ticket alone, and can still read the earlier checkpoints.

**Acceptance:**

1. Given a checkpoint written 20 days ago, when the resuming worker opens the ticket, then the checkpoint is shown unchanged.
2. Given the Resume here section was corrected in the tracker and synced back, when the resuming worker opens the ticket, then it sees the corrected text.
3. Given a ticket with no checkpoint, when the resuming worker opens it, then it sees 'no checkpoint: ask the coordinator' and no next action is invented.
4. Given earlier checkpoints kept in the ticket's history, when compaction has folded the open log down to the current snapshot, then the resuming worker still sees the current checkpoint and those earlier checkpoints. Folded-away event lines need not still be present. A closed ticket's last snapshot, including its last checkpoint, is kept and never deleted (C-004); an older snapshot of that same closed ticket may be replaced by the newest.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-004

**Objective:** O-001

### FR-008

**Capability:** Re-run the recorded smoke check at the recorded baseline revision and see whether the baseline is green or red

**User:** PER-001

**Outcome:** The resuming worker sees whether the baseline is green or red before building on it.

**Acceptance:**

1. Given a recorded smoke check that passes, when the resuming worker re-runs it, then it sees 'baseline green' and the revision.
2. Given a recorded smoke check that fails, when the resuming worker re-runs it, then it sees 'baseline red: stop new work' and the failing check.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-004

**Objective:** O-001

### FR-009

**Capability:** See each pending gate and any claim mismatch, with a link to its authoritative record, from the copy the last sync brought back

**User:** PER-001

**Outcome:** The resuming worker sees the gate or claim that would stop it, and when that copy was brought back, before it acts.

**Acceptance:**

1. Given the claim is held under another worker identity, when the resuming worker reads the checkpoint, then it sees 'claim mismatch', both identities and the link to the claim record.
2. Given a review of a41c0d2 is pending, when the resuming worker reads the checkpoint, then it sees 'gate pending: review of a41c0d2' with its link.
3. Given the claim, the pending gates and the current revision were last brought back at 09:45, when the resuming worker reads the checkpoint with no network, then those three are the copies from that sync and it sees 'as of 09:45' beside them.
4. Given the copy's time is shown and Rick has not set a freshness limit, when the resuming worker reads the checkpoint offline, then the product shows the copy and its time and does not decide whether that age is too old (Q-017).

**Priority:** must

**Shown in:** report

**Journey stage:** ST-005

**Objective:** O-001

### FR-010

**Capability:** See every verdict and approval with the revision it covers, and never as covering a later revision

**User:** PER-001

**Outcome:** The resuming worker sees which revision a verdict or approval covers, and that it does not cover a later one.

**Acceptance:**

1. Given a passing verdict on 8996527e and a current revision a41c0d2, when the resuming worker reads the checkpoint, then it sees 'verdict at 8996527e; a41c0d2 not reviewed'.
2. Given the sponsor's approval of a41c0d2 and a current revision a41c0d2, when the resuming worker reads the checkpoint, then it sees 'approved by the sponsor at a41c0d2'.
3. Given a verdict recorded with no revision, when the resuming worker reads the checkpoint, then it sees 'verdict: revision unknown' and the verdict covers nothing.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-005

**Objective:** O-004

### FR-011

**Capability:** Record a new checkpoint after a permitted action, keeping the earlier one in the ticket's history

**User:** PER-001

**Outcome:** The next worker starts from the latest state, and the trail stays.

**Acceptance:**

1. Given a permitted action completed, when the resuming worker records a new checkpoint, then the ticket shows it and the earlier checkpoint is in the ticket's history.
2. Given the resuming worker does not hold the claim, when it tries to record a next action, then it is refused with 'claim held by' and the holder, and it is told it may record a blocker instead.

**Priority:** must

**Shown in:** conversation

**Journey stage:** ST-006

**Objective:** O-001

### FR-012

**Capability:** Stop at a blocker by recording it, its link, and who can clear it, whether or not the worker holds the claim

**User:** PER-001

**Outcome:** A stop is as clear to the next reader as a step forward.

**Acceptance:**

1. Given a claim mismatch, when the resuming worker records the blocker, then the ticket shows status blocked, the blocker text, its link and who can clear it.
2. Given a blocker with no link, when the resuming worker records it, then it is refused with 'link the authoritative record'.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-006

**Objective:** O-001

### FR-013

**Capability:** Delegate subtasks under a parent, each with its own holder and its own checkpoint

**User:** PER-004

**Outcome:** Parallel work starts with every subtask traceable to its parent and holder.

**Acceptance:**

1. Given a parent ticket, when the coordinator delegates four subtasks, then each names the parent, its holder and an empty checkpoint.
2. Given a holder name that matches no known worker, when the coordinator delegates, then it is refused and the name is shown.

**Priority:** should

**Shown in:** conversation

**Journey stage:** ST-007

**Objective:** O-002

### FR-014

**Capability:** Change different fields of the same item in parallel with other workers, and have every change kept whatever order the work is combined in

**User:** PER-002

**Outcome:** The coordinator sees every worker's change to the item after combining, with who made each.

**Acceptance:**

1. Given worker 1 has changed the parent's priority and worker 2 its title, when the coordinator combines their changes in either order, then the coordinator is told both changes are present and who made each.
2. Given one worker's changes cannot be read, when the coordinator combines the work, then the coordinator is told which worker's changes are missing and nothing is combined.

**Priority:** should

**Shown in:** conversation

**Journey stage:** ST-008

**Objective:** O-002

### FR-015

**Capability:** See a conflict, listing both values, their authors and when each was made, whenever parallel work gives one field two different values

**User:** PER-004

**Outcome:** No worker's value is lost to combine order.

**Acceptance:**

1. Given two of four workers gave the parent two different titles, when the coordinator combines the four workers' changes in any of the 24 combine orders, then a conflict shows both titles and neither is applied silently.
2. Given two workers set the same field to the same value, when their changes are combined, then no conflict is shown.

**Priority:** should

**Shown in:** report

**Journey stage:** ST-009

**Objective:** O-002

### FR-016

**Capability:** Resolve a same-field conflict by choosing a value and recording who chose it and why

**User:** PER-004

**Outcome:** Every disagreement ends with a named decision a reader can find.

**Acceptance:**

1. Given an open conflict, when the coordinator chooses a value with a reason, then the item shows the value and the conflict shows resolved, by whom and why.
2. Given a choice with no reason, when the coordinator records it, then it is refused with 'give a reason'.

**Priority:** should

**Shown in:** conversation

**Journey stage:** ST-009

**Objective:** O-002

### FR-017

**Capability:** Have a change made long ago to an item that is still open reach that item when the work is combined

**User:** PER-004

**Outcome:** The coordinator sees the late change on the open item, with who made it.

**Acceptance:**

1. Given a change made 3 weeks ago to an item that is still open, when the coordinator combines that work, then the item shows the change and who made it.
2. Given compaction has folded that open item to its current snapshot, when the coordinator combines the late change, then the change is still visible on the item (C-004, NFR-004).

**Priority:** should

**Shown in:** report

**Journey stage:** ST-009

**Objective:** O-002

### FR-018

**Capability:** Read, in the same sync run, any duplicate tracker ticket a race created, with both links and which one is proposed to survive

**User:** PER-004

**Outcome:** Duplicates are caught the day they happen.

**Acceptance:**

1. Given two sync runs both created a ticket for one item, when the second run ends, then its report names both tickets and the proposed survivor.
2. Given the tracker cannot list tickets during the run, when it ends, then the report says duplicates could not be checked.

**Priority:** should

**Shown in:** report

**Journey stage:** ST-010

**Objective:** O-003

### FR-019

**Capability:** See, for each subtask under review, the evidence for the revision named in the review request, marked current or stale

**User:** PER-005

**Outcome:** The verdict is about exactly the revision under review.

**Acceptance:**

1. Given a review request for revision a41c0d2 and evidence from 8996527e, when the reviewer opens the subtask, then that evidence is marked stale.
2. Given no evidence for the requested revision, when the reviewer opens the subtask, then it sees 'no evidence for a41c0d2'.

**Priority:** should

**Shown in:** report

**Journey stage:** ST-011

**Objective:** O-004

### FR-020

**Capability:** See, before approving a parent's close, each subtask's state, its verdict and whether its evidence is current

**User:** PER-003

**Outcome:** The sponsor approves a close knowing the state of every part.

**Acceptance:**

1. Given a parent with four subtasks, when the sponsor reviews the close, then each subtask shows its state, its verdict with the revision it covers, and current or stale evidence.
2. Given a subtask with no verdict, when the sponsor reviews the close, then it shows 'no verdict'.

**Priority:** should

**Shown in:** report

**Journey stage:** ST-012

**Objective:** O-004

### FR-021

**Capability:** See recent activity across tickets for a chosen window, 14 days by default: who picked up what, status and priority changes, handoffs and blockers, each linked to its ticket

**User:** PER-003

**Outcome:** The sponsor catches up without reading transcripts.

**Acceptance:**

1. Given 3 handoffs in the last 14 days, when the sponsor asks for recent activity, then all 3 appear with their tickets and workers.
2. Given no activity in the window, when the sponsor asks for recent activity, then it shows 'no handoffs, status changes or blockers in the last 14 days'.

**Priority:** should

**Shown in:** report

**Journey stage:** ST-013

**Objective:** O-005

### FR-022

**Capability:** Leave a note on a published snapshot of a plan or design and receive an acknowledgement with an identifier

**User:** PER-006

**Outcome:** Feedback given on the page is recorded where it was given.

**Acceptance:**

1. Given a published snapshot, when the reader adds a note, then the note is acknowledged with an identifier.
2. Given a note on a snapshot that has since been replaced, when the reader adds it, then the reader is told which newer snapshot exists.

**Priority:** should

**Shown in:** conversation

**Journey stage:** ST-014

**Objective:** O-005

### FR-023

**Capability:** Turn open annotations into a proposed change to the source document, each part naming the annotation it answers

**User:** PER-004

**Outcome:** Feedback becomes a reviewable change.

**Acceptance:**

1. Given 2 open annotations, when the coordinator proposes changes, then each part names its annotation.
2. Given an annotation that needs a decision rather than an edit, when the coordinator proposes changes, then it becomes an open question naming the annotation.

**Priority:** should

**Shown in:** conversation

**Journey stage:** ST-015

**Objective:** O-005

### FR-024

**Capability:** Accept or decline each part of a proposed change, giving a reason for each decline

**User:** PER-003

**Outcome:** Each annotation gets an answer.

**Acceptance:**

1. Given a proposed change answering 2 annotations, when the sponsor declines one with a reason, then that annotation shows 'declined' and the reason.
2. Given a decline with no reason, when the sponsor records it, then it is refused with 'give a reason'.

**Priority:** should

**Shown in:** conversation

**Journey stage:** ST-016

**Objective:** O-005

### FR-025

**Capability:** Read a republished snapshot that shows every annotation still unresolved

**User:** PER-003

**Outcome:** No feedback is lost by publishing again.

**Acceptance:**

1. Given 1 unresolved annotation, when the snapshot is republished, then the annotation is visible on the new snapshot.
2. Given an annotation whose paragraph was rewritten, when the snapshot is republished, then it appears in a 'notes whose text moved' list.

**Priority:** should

**Shown in:** report

**Journey stage:** ST-017

**Objective:** O-005

### FR-026

**Capability:** Resolve a conflict on the Resume here section by choosing which text stands, and giving a reason

**User:** PER-002

**Outcome:** Every Resume here conflict ends in a named choice the next reader can find.

**Acceptance:**

1. Given a conflict between the sponsor's text and the holding worker's, when the holding worker resolves it, then the sponsor's text stands and the sync report records who chose and why.
2. Given a resolution with no reason, when the holding worker records it, then it is refused with 'give a reason'.

**Priority:** must

**Shown in:** conversation

**Journey stage:** ST-002

**Objective:** O-002

### FR-029

**Capability:** See whether the next action is permitted before acting

**User:** PER-001

**Outcome:** The resuming worker sees a permitted or not-permitted next action before it acts.

**Acceptance:**

1. Given a green baseline, current evidence, every prerequisite done, no pending gate and a matching claim, when the resuming worker reads the checkpoint, then the next action is shown as permitted.
2. Given a pending gate or a claim mismatch, when the resuming worker reads the checkpoint, then the next action is shown as not permitted.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-005

**Objective:** O-001

### FR-030

**Capability:** Keep the Resume here text that was not chosen, as a note on the ticket

**User:** PER-002

**Outcome:** Neither text from a Resume here conflict is lost.

**Acceptance:**

1. Given a resolved Resume here conflict, when the next reader opens the ticket, then the text that was not chosen is still visible as a note, with who wrote it.
2. Given a resolution that drops the other text, when the holding worker records it, then it is refused with 'keep the other text as a note'.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-002

**Objective:** O-002

### FR-031

**Capability:** Have a change made long ago to an item that has since closed come to the coordinator as a decision, and not be applied

**User:** PER-004

**Outcome:** The coordinator sees the late change as a decision naming the item, the change and its author; the closed item is unchanged.

**Acceptance:**

1. Given a change made 3 weeks ago to an item closed since, when the coordinator combines that work, then the change is not applied and the coordinator sees it as a decision naming the item, the change and its author.
2. Given that closed item's last snapshot is in the archive, when the coordinator reads the decision, then the last checkpoint on that snapshot is still there (C-004).

**Priority:** should

**Shown in:** report

**Journey stage:** ST-009

**Objective:** O-002

### FR-032

**Capability:** Be asked, when a session ends, for a checkpoint on every ticket still in progress that the session changed

**User:** PER-002

**Outcome:** A ticket cannot go quiet without the coordinator seeing that its checkpoint is missing.

**Acceptance:**

1. Given a session that changed a ticket still in progress and recorded no checkpoint, when the session ends, then the ticket shows 'no checkpoint' and the coordinator is told.
2. Given a checkpoint recorded in that session, when the session ends, then the check says the ticket has a checkpoint and does not ask again.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-001

**Objective:** O-001

### FR-027

**Capability:** See whether each prerequisite of the ticket is done, including prerequisites closed long ago

**User:** PER-001

**Outcome:** The resuming worker sees whether each prerequisite is done, and sees the next action as not permitted while one is unfinished.

**Acceptance:**

1. Given a prerequisite closed 30 days ago, when the resuming worker reads the checkpoint, then it sees the prerequisite as done and the next action as dependency-ready.
2. Given one prerequisite still in progress, when the resuming worker reads the checkpoint, then it sees 'waiting on' that prerequisite with its link, and the next action is shown as not permitted.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-005

**Objective:** O-001

### FR-028

**Capability:** Have a parent's close refused while any subtask is open or rests on stale evidence

**User:** PER-003

**Outcome:** A parent closes only when its parts are done on current evidence.

**Acceptance:**

1. Given a parent with one subtask in progress, when closing is requested, then the close is refused and that subtask is named.
2. Given all subtasks done but one verdict covers an older revision, when closing is requested, then the close is refused and that subtask is named as stale.
3. Given all subtasks done with verdicts for their current revisions, when the sponsor approves, then the parent closes and the approval names the sponsor and the date.

**Priority:** should

**Shown in:** report

**Journey stage:** ST-012

**Objective:** O-004

### FR-033

**Capability:** See which version each workflow import resolved to, and which gates applied, so evidence for one blueprint is never read as covering another

**User:** PER-001

**Outcome:** The resuming worker never acts on an approval or a benchmark from a blueprint the workflow no longer resolves to.

**Acceptance:**

1. Given a checkpoint recorded while an import resolved to blueprint A, when the resuming worker reads it while the same version range resolves to blueprint B, then the checkpoint still names the next step, the evidence recorded for A is shown as not covering B, and the next action is shown as not permitted.
2. Given a checkpoint with no workflow imports, when the resuming worker reads it, then it reads exactly as before.

**Priority:** must

**Shown in:** report

**Journey stage:** ST-005

**Objective:** O-001

<!-- /prd-forge:details -->
