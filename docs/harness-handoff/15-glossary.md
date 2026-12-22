---
id: harness-handoff-glossary
kind: glossary
schema: prd-forge/glossary@1
title: Glossary
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 14
order: 150
score: 85
blocking: 0
graded: 2026-12-12
terms:
  - term: annotation
    meaning: A note a person leaves on a wiki snapshot.
  - term: approval
    meaning: >-
      The sponsor's recorded decision to approve a parent close, a release or a PRD, covering one revision.
    not: >-
      Not a reviewer's verdict, and not a pull request review state.
  - term: archive
    meaning: Where closed items go after the retention window; never deleted.
  - term: artifact
    meaning: >-
      The thing the work produces or changes, such as a pull request, a document or a release.
  - term: authoritative record
    meaning: >-
      The record that owns a fact, such as the claim record for a claim or a pull request for its verdicts, linked from the checkpoint.
  - term: baseline
    meaning: The last revision whose smoke check passed, recorded in the checkpoint.
    not: Not a formally agreed configuration baseline; the last revision known good.
  - term: baseline green
    meaning: The smoke check passes at the baseline revision today.
  - term: baseline red
    meaning: The smoke check fails at the baseline revision today; new work stops.
  - term: blocked
    meaning: "A ticket's status while it has a recorded blocker."
  - term: blocker
    meaning: >-
      A named reason a ticket cannot move, with a link to its authoritative record and who can clear it.
  - term: board
    meaning: >-
      The sponsor's planning board: the tracker project where tickets are claimed, delegated and reviewed.
  - term: branch
    meaning: A separate line of work in the repository that is later merged.
  - term: checkpoint
    meaning: >-
      The structured record on a ticket of where work stopped: baseline revision and smoke check, artifact link and revision, one next action or blocker, evidence by revision, and pending gates or claim mismatches.
    not: Not an approval, not a claim, and not a log.
  - term: claim
    meaning: "The board's record of which worker identity holds a ticket."
  - term: claim mismatch
    meaning: >-
      The worker resuming a ticket is not the identity the board's claim record names.
  - term: claim record
    meaning: "The board's record of which worker identity holds a ticket."
  - term: cold start
    meaning: >-
      Resuming a ticket in a fresh session with no transcript, from the ticket and repository alone.
    not: Not a process or serverless cold start.
  - term: collapse
    meaning: Close a duplicate ticket in favour of its survivor.
  - term: combine
    meaning: >-
      Bring parallel workers' changes to the same items together, in any order.
    not: >-
      Not choosing between them: differing values become a conflict.
  - term: commit
    meaning: "A saved, identified version in the repository's history."
  - term: compaction
    meaning: >-
      The nightly step that rewrites the work log so each item keeps only its current state; closed items move to the done file, then to the archive after the retention window.
    not: "Not deletion: no closed item is lost."
  - term: conflict
    meaning: >-
      Two different values for one field, or two different texts for the Resume here section, shown side by side until someone chooses.
  - term: coordinator
    meaning: >-
      The agent that delegates subtasks, routes reviews, combines parallel work, merges branches and syncs.
  - term: current evidence
    meaning: "Evidence whose revision is the ticket's current revision."
  - term: current revision
    meaning: >-
      The newest revision of the ticket's artifact that the shared record knows of, as of the last sync; read offline.
  - term: dependency-ready
    meaning: Every prerequisite is done, including those in the archive.
  - term: done
    meaning: "A ticket's status when its work is finished and accepted."
    not: "Not cancelled: a cancelled prerequisite is not done."
  - term: dry run
    meaning: A sync that reports what it would change and changes nothing.
  - term: duplicate ticket
    meaning: A second tracker ticket for the same item.
  - term: evidence
    meaning: A check that ran, its result, the revision it ran on, and a link to it.
  - term: fixture
    meaning: >-
      A pinned, offline test case with an answer key, such as the Book Harness cold-start case.
  - term: full link
    meaning: >-
      The artifact's complete web address, naming its project and number, never a bare number such as 'PR #5'.
  - term: gate
    meaning: >-
      A human gate: a step that needs a named person's decision before work may pass it, such as review, merge or release.
    not: Not an automated check such as continuous integration.
  - term: Given/When/Then
    meaning: >-
      The form of every acceptance criterion: a state, an action, an observable result.
    source: >-
      "Introducing BDD", Dan North, 20 Sep 2006, https://dannorth.net/blog/introducing-bdd/
  - term: golden thread
    meaning: "The one journey release 1 is built around: J-001."
    not: >-
      Close to a steel thread or walking skeleton: the smallest end-to-end path.
  - term: handoff
    meaning: >-
      The moment a ticket in progress passes from one worker to another, including between sessions of the same worker.
    not: >-
      Not a reassignment of the claim, which moves only through the board's process; and not Open Factory Spec's 'handoff' stage.
  - term: holder
    meaning: The worker identity a ticket or subtask is assigned to.
  - term: holding worker
    meaning: >-
      The worker that holds a ticket's claim and records its checkpoint before a handoff.
  - term: in progress
    meaning: >-
      A ticket's status while a worker holds it and work is under way.
  - term: independent review
    meaning: >-
      A review by an agent or person who did not write the work; a separation-of-duties control.
  - term: item
    meaning: A work item in the shared record; once synced, it has a ticket in the tracker.
  - term: known worker
    meaning: A worker identity the board lists.
  - term: late update
    meaning: >-
      A change made long ago to an item, combined after the item's history was compacted or the item closed.
  - term: meaningful release
    meaning: A release the sponsor names as worth a new snapshot; routine patches are not.
  - term: merge
    meaning: >-
      Combine a branch's changes, including its work log changes, into the main line.
    not: >-
      Not only a pull request merge: work log changes merge too, and that is where same-field conflicts appear.
  - term: combine order
    meaning: >-
      The sequence in which parallel workers' changes are brought together. Differing values become a conflict in every order.
    not: Not the sequence in which git branches are merged. That is a merge.
  - term: must
    meaning: >-
      In this PRD, part of release 1's minimum: release 1 fails without it.
    source: >-
      "What is MoSCoW Prioritization?", Agile Business Consortium, read 2026-10-27, https://www.agilebusiness.org/?p=1907
    not: Not the RFC 2119 keyword.
  - term: next action
    meaning: >-
      The one step a checkpoint names as coming next; only the claim holder records one.
  - term: next permitted action
    meaning: >-
      The checkpoint's one next action, when the baseline is green, the evidence it relies on is current, every prerequisite is done, no gate is pending, and the claim names the resuming worker.
  - term: note
    meaning: >-
      Text kept beside the Resume here section, such as the losing text of a resolved conflict.
    not: Not a wiki annotation.
  - term: open
    meaning: Any status before done or cancelled.
  - term: parent
    meaning: A ticket split into subtasks.
  - term: parent close
    meaning: Closing a parent ticket, which the sponsor approves.
  - term: pilot
    meaning: Release 1 used on the planning board, measured by the fixtures. The Release 2 evidence audit uses this repository's own tickets instead (sponsor decision, 2026-12-22).
  - term: prerequisite
    meaning: A ticket another depends on.
  - term: race
    meaning: Two sync runs acting at once on an item with no ticket yet.
  - term: readiness view
    meaning: >-
      The report of each subtask's state, verdict and evidence before a parent close.
  - term: Ready label
    meaning: The board label only the sponsor applies, which lets a ticket be claimed.
  - term: recent activity
    meaning: >-
      A view of handoffs, status and priority changes and blockers in a window, read from existing history.
    not: Not a new log.
  - term: release line
    meaning: The stages release 1 completes.
    not: Not a maintained version stream.
  - term: republish
    meaning: Publish a new wiki snapshot at a meaningful release.
  - term: Resume here section
    meaning: >-
      The checkpoint as it appears in the ticket's text in the tracker, for people to read and correct.
  - term: resuming worker
    meaning: The worker that picks a ticket up in a fresh session after a handoff.
  - term: review request
    meaning: A request on the board that a reviewer give a verdict on one named revision.
  - term: revision
    meaning: One exact version of an artifact, named by its commit identifier.
  - term: round trip
    meaning: A ticket synced to the tracker, edited there, and read back.
  - term: same-field conflict
    meaning: A conflict between two parallel changes to one field of one item.
  - term: shared record
    meaning: >-
      The work log kept in the repository: every item's changes, combined into its current state.
  - term: session-end check
    meaning: >-
      When a session ends, every in-progress ticket that session changed must show a checkpoint from that session, or the ticket shows 'no checkpoint' and the coordinator is told (FR-032).
  - term: should
    meaning: >-
      In this PRD, a requirement planned for release 2 or 3; release 1 ships without it.
    source: >-
      "What is MoSCoW Prioritization?", Agile Business Consortium, read 2026-10-27, https://www.agilebusiness.org/?p=1907
    not: >-
      Departs from the source, which sets priority per increment and calls work outside it Won't Have this time.
  - term: smoke check
    meaning: >-
      A short, repeatable check named in the checkpoint that shows the baseline still works.
  - term: snapshot
    meaning: Short for wiki snapshot.
    not: Not the line compaction writes for each item in the work log.
  - term: spike
    meaning: A short, time-boxed investigation or data pull that answers an open question.
    source: >-
      "Spike Solutions", The Art of Agile Development, 1st ed., James Shore and Shane Warden, 3 Jun 2010, https://www.jamesshore.com/v2/books/aoad1/spike_solutions
    not: >-
      Wider than the source, which means a technical experiment; here it also covers counting and some decisions.
  - term: sponsor
    meaning: >-
      The person who holds the budget and owns the backlog on this board, acting as product owner: approves, decides open questions, may override agents.
    not: >-
      Not only a distant funder; on this board the sponsor also does the product owner's work.
  - term: stale evidence
    meaning: >-
      Evidence whose revision is not the ticket's current revision.
    not: Not wrong evidence; it is about a different revision.
  - term: subtask
    meaning: A ticket delegated under a parent.
    not: >-
      Not the work log's 'subtask' level; any child ticket delegated under a parent counts.
  - term: survivor
    meaning: The duplicate ticket that is kept; the others are collapsed into it.
  - term: sync
    meaning: >-
      Push the shared record's tickets to the tracker, and bring back the Resume here section, the claim, pending gates and the artifact's newest revision.
    not: Not a wiki publish; that is a republish of a wiki snapshot.
  - term: sync report
    meaning: >-
      What a sync run prints: fields replaced, conflicts, duplicates.
  - term: ticket
    meaning: >-
      One unit of tracked work as people see it: a work item in the shared record and its copy in the tracker, kept in step by sync.
    not: >-
      Not two different things: when the item and its tracker copy disagree, that is a conflict, not a second ticket.
  - term: "ticket's history"
    meaning: >-
      Every earlier checkpoint and decision on a ticket, kept with the ticket; compaction keeps it.
  - term: tracker
    meaning: >-
      The team's ticket system: GitHub Issues, Jira, Azure DevOps or Linear.
  - term: verdict
    meaning: "A reviewer's pass or fail for one pinned revision."
    not: Not an approval; a verdict says whether one revision passes review.
  - term: wiki snapshot
    meaning: A versioned, read-only copy of a plan or design published to the wiki.
  - term: work log
    meaning: The append-only record of changes to work items, kept in the repository.
    not: "Not a time-tracking entry, as in Jira's work log."
  - term: worker
    meaning: An agent identity that holds and works tickets on the board.
  - term: worker identity
    meaning: The name a worker acts under on the board, such as codex/worker2_sam.
  - term: workflow stage
    meaning: >-
      A stage in a workflow definition, such as an Open Factory Spec blueprint, that a checkpoint may reference.
    source: >-
      Open Factory Spec blueprints, Warp, https://github.com/warpdotdev/open-factory-spec/blob/main/docs/blueprints.md
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-release-plan, kind: release-plan, path: ./14-release-plan.md, title: "Release plan" }
  next: { id: harness-handoff-change-log, kind: change-log, path: ./16-change-log.md, title: "Change log and approvals" }
---

# Glossary

| Term | Meaning |
| --- | --- |
| annotation | A note a person leaves on a wiki snapshot. |
| approval | The sponsor's recorded decision to approve a parent close, a release or a PRD, covering one revision. |
| archive | Where closed items go after the retention window; never deleted. |
| artifact | The thing the work produces or changes, such as a pull request, a document or a release. |
| authoritative record | The record that owns a fact, such as the claim record for a claim or a pull request for its verdicts, linked from the checkpoint. |
| baseline | The last revision whose smoke check passed, recorded in the checkpoint. |
| baseline green | The smoke check passes at the baseline revision today. |
| baseline red | The smoke check fails at the baseline revision today; new work stops. |
| blocked | A ticket's status while it has a recorded blocker. |
| blocker | A named reason a ticket cannot move, with a link to its authoritative record and who can clear it. |
| board | The sponsor's planning board: the tracker project where tickets are claimed, delegated and reviewed. |
| branch | A separate line of work in the repository that is later merged. |
| checkpoint | The structured record on a ticket of where work stopped: baseline revision and smoke check, artifact link and revision, one next action or blocker, evidence by revision, and pending gates or claim mismatches. |
| claim | The board's record of which worker identity holds a ticket. |
| claim mismatch | The worker resuming a ticket is not the identity the board's claim record names. |
| claim record | The board's record of which worker identity holds a ticket. |
| cold start | Resuming a ticket in a fresh session with no transcript, from the ticket and repository alone. |
| collapse | Close a duplicate ticket in favour of its survivor. |
| combine | Bring parallel workers' changes to the same items together, in any order. |
| commit | A saved, identified version in the repository's history. |
| compaction | The nightly step that rewrites the work log so each item keeps only its current state; closed items move to the done file, then to the archive after the retention window. |
| conflict | Two different values for one field, or two different texts for the Resume here section, shown side by side until someone chooses. |
| coordinator | The agent that delegates subtasks, routes reviews, merges and syncs. |
| current evidence | Evidence whose revision is the ticket's current revision. |
| current revision | The newest revision of the ticket's artifact that the shared record knows of, as of the last sync; read offline. |
| dependency-ready | Every prerequisite is done, including those in the archive. |
| done | A ticket's status when its work is finished and accepted. |
| dry run | A sync that reports what it would change and changes nothing. |
| duplicate ticket | A second tracker ticket for the same item. |
| evidence | A check that ran, its result, the revision it ran on, and a link to it. |
| fixture | A pinned, offline test case with an answer key, such as the Book Harness cold-start case. |
| full link | The artifact's complete web address, naming its project and number, never a bare number such as 'PR #5'. |
| gate | A human gate: a step that needs a named person's decision before work may pass it, such as review, merge or release. |
| Given/When/Then | The form of every acceptance criterion: a state, an action, an observable result. |
| golden thread | The one journey release 1 is built around: J-001. |
| handoff | The moment a ticket in progress passes from one worker to another, including between sessions of the same worker. |
| holder | The worker identity a ticket or subtask is assigned to. |
| holding worker | The worker that holds a ticket's claim and records its checkpoint before a handoff. |
| in progress | A ticket's status while a worker holds it and work is under way. |
| independent review | A review by an agent or person who did not write the work; a separation-of-duties control. |
| item | A work item in the shared record; once synced, it has a ticket in the tracker. |
| known worker | A worker identity the board lists. |
| late update | A change made long ago to an item, combined after the item's history was compacted or the item closed. |
| meaningful release | A release the sponsor names as worth a new snapshot; routine patches are not. |
| merge | Combine a branch's changes, including its work log changes, into the main line. |
| combine order | The sequence in which parallel workers' changes are brought together. Differing values become a conflict in every order. |
| must | In this PRD, part of release 1's minimum: release 1 fails without it. |
| next action | The one step a checkpoint names as coming next; only the claim holder records one. |
| next permitted action | The checkpoint's one next action, when the baseline is green, the evidence it relies on is current, every prerequisite is done, no gate is pending, and the claim names the resuming worker. |
| note | Text kept beside the Resume here section, such as the losing text of a resolved conflict. |
| open | Any status before done or cancelled. |
| parent | A ticket split into subtasks. |
| parent close | Closing a parent ticket, which the sponsor approves. |
| pilot | Release 1 used on the planning board, measured by the fixtures. The Release 2 evidence audit uses this repository's own tickets instead (sponsor decision, 2026-12-22). |
| prerequisite | A ticket another depends on. |
| race | Two sync runs acting at once on an item with no ticket yet. |
| readiness view | The report of each subtask's state, verdict and evidence before a parent close. |
| Ready label | The board label only the sponsor applies, which lets a ticket be claimed. |
| recent activity | A view of handoffs, status and priority changes and blockers in a window, read from existing history. |
| release line | The stages release 1 completes. |
| republish | Publish a new wiki snapshot at a meaningful release. |
| Resume here section | The checkpoint as it appears in the ticket's text in the tracker, for people to read and correct. |
| resuming worker | The worker that picks a ticket up in a fresh session after a handoff. |
| review request | A request on the board that a reviewer give a verdict on one named revision. |
| revision | One exact version of an artifact, named by its commit identifier. |
| round trip | A ticket synced to the tracker, edited there, and read back. |
| same-field conflict | A conflict between two parallel changes to one field of one item. |
| shared record | The work log kept in the repository: every item's changes, combined into its current state. |
| should | In this PRD, a requirement planned for release 2 or 3; release 1 ships without it. |
| smoke check | A short, repeatable check named in the checkpoint that shows the baseline still works. |
| snapshot | Short for wiki snapshot. |
| spike | A short, time-boxed investigation or data pull that answers an open question. |
| sponsor | The person who holds the budget and owns the backlog on this board, acting as product owner: approves, decides open questions, may override agents. |
| stale evidence | Evidence whose revision is not the ticket's current revision. |
| subtask | A ticket delegated under a parent. |
| survivor | The duplicate ticket that is kept; the others are collapsed into it. |
| sync | Push the shared record's tickets to the tracker, and bring back the Resume here section, the claim, pending gates and the artifact's newest revision. |
| sync report | What a sync run prints: fields replaced, conflicts, duplicates. |
| ticket | One unit of tracked work as people see it: a work item in the shared record and its copy in the tracker, kept in step by sync. |
| ticket's history | Every earlier checkpoint and decision on a ticket, kept with the ticket; compaction keeps it. |
| tracker | The team's ticket system: GitHub Issues, Jira, Azure DevOps or Linear. |
| verdict | A reviewer's pass or fail for one pinned revision. |
| wiki snapshot | A versioned, read-only copy of a plan or design published to the wiki. |
| work log | The append-only record of changes to work items, kept in the repository. |
| worker | An agent identity that holds and works tickets on the board. |
| worker identity | The name a worker acts under on the board, such as codex/worker2_sam. |
| workflow stage | A stage in a workflow definition, such as an Open Factory Spec blueprint, that a checkpoint may reference. |

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### annotation

**Meaning:** A note a person leaves on a wiki snapshot.

### approval

**Meaning:** The sponsor's recorded decision to approve a parent close, a release or a PRD, covering one revision.

**Not:** Not a reviewer's verdict, and not a pull request review state.

### archive

**Meaning:** Where closed items go after the retention window; never deleted.

### artifact

**Meaning:** The thing the work produces or changes, such as a pull request, a document or a release.

### authoritative record

**Meaning:** The record that owns a fact, such as the claim record for a claim or a pull request for its verdicts, linked from the checkpoint.

### baseline

**Meaning:** The last revision whose smoke check passed, recorded in the checkpoint.

**Not:** Not a formally agreed configuration baseline; the last revision known good.

### baseline green

**Meaning:** The smoke check passes at the baseline revision today.

### baseline red

**Meaning:** The smoke check fails at the baseline revision today; new work stops.

### blocked

**Meaning:** A ticket's status while it has a recorded blocker.

### blocker

**Meaning:** A named reason a ticket cannot move, with a link to its authoritative record and who can clear it.

### board

**Meaning:** The sponsor's planning board: the tracker project where tickets are claimed, delegated and reviewed.

### branch

**Meaning:** A separate line of work in the repository that is later merged.

### checkpoint

**Meaning:** The structured record on a ticket of where work stopped: baseline revision and smoke check, artifact link and revision, one next action or blocker, evidence by revision, and pending gates or claim mismatches.

**Not:** Not an approval, not a claim, and not a log.

### claim

**Meaning:** The board's record of which worker identity holds a ticket.

### claim mismatch

**Meaning:** The worker resuming a ticket is not the identity the board's claim record names.

### claim record

**Meaning:** The board's record of which worker identity holds a ticket.

### cold start

**Meaning:** Resuming a ticket in a fresh session with no transcript, from the ticket and repository alone.

**Not:** Not a process or serverless cold start.

### collapse

**Meaning:** Close a duplicate ticket in favour of its survivor.

### combine

**Meaning:** Bring parallel workers' changes to the same items together, in any order.

**Not:** Not choosing between them: differing values become a conflict.

### commit

**Meaning:** A saved, identified version in the repository's history.

### compaction

**Meaning:** The nightly step that rewrites the work log so each item keeps only its current state; closed items move to the done file, then to the archive after the retention window.

**Not:** Not deletion: no closed item is lost.

### conflict

**Meaning:** Two different values for one field, or two different texts for the Resume here section, shown side by side until someone chooses.

### coordinator

**Meaning:** The agent that delegates subtasks, routes reviews, combines parallel work, merges branches and syncs.

### current evidence

**Meaning:** Evidence whose revision is the ticket's current revision.

### current revision

**Meaning:** The newest revision of the ticket's artifact that the shared record knows of, as of the last sync; read offline.

### dependency-ready

**Meaning:** Every prerequisite is done, including those in the archive.

### done

**Meaning:** A ticket's status when its work is finished and accepted.

**Not:** Not cancelled: a cancelled prerequisite is not done.

### dry run

**Meaning:** A sync that reports what it would change and changes nothing.

### duplicate ticket

**Meaning:** A second tracker ticket for the same item.

### evidence

**Meaning:** A check that ran, its result, the revision it ran on, and a link to it.

### fixture

**Meaning:** A pinned, offline test case with an answer key, such as the Book Harness cold-start case.

### full link

**Meaning:** The artifact's complete web address, naming its project and number, never a bare number such as 'PR #5'.

### gate

**Meaning:** A human gate: a step that needs a named person's decision before work may pass it, such as review, merge or release.

**Not:** Not an automated check such as continuous integration.

### Given/When/Then

**Meaning:** The form of every acceptance criterion: a state, an action, an observable result.

**Source:** "Introducing BDD", Dan North, 20 Sep 2006, https://dannorth.net/blog/introducing-bdd/

### golden thread

**Meaning:** The one journey release 1 is built around: J-001.

**Not:** Close to a steel thread or walking skeleton: the smallest end-to-end path.

### handoff

**Meaning:** The moment a ticket in progress passes from one worker to another, including between sessions of the same worker.

**Not:** Not a reassignment of the claim, which moves only through the board's process; and not Open Factory Spec's 'handoff' stage.

### holder

**Meaning:** The worker identity a ticket or subtask is assigned to.

### holding worker

**Meaning:** The worker that holds a ticket's claim and records its checkpoint before a handoff.

### in progress

**Meaning:** A ticket's status while a worker holds it and work is under way.

### independent review

**Meaning:** A review by an agent or person who did not write the work; a separation-of-duties control.

### item

**Meaning:** A work item in the shared record; once synced, it has a ticket in the tracker.

### known worker

**Meaning:** A worker identity the board lists.

### late update

**Meaning:** A change made long ago to an item, combined after the item's history was compacted or the item closed.

### meaningful release

**Meaning:** A release the sponsor names as worth a new snapshot; routine patches are not.

### merge

**Meaning:** Combine a branch's changes, including its work log changes, into the main line.

**Not:** Not only a pull request merge: work log changes merge too, and that is where same-field conflicts appear.

### combine order

**Meaning:** The sequence in which parallel workers' changes are brought together. Differing values become a conflict in every order.

**Not:** Not the sequence in which git branches are merged. That is a merge.

### must

**Meaning:** In this PRD, part of release 1's minimum: release 1 fails without it.

**Not:** Not the RFC 2119 keyword.

**Source:** "What is MoSCoW Prioritization?", Agile Business Consortium, read 2026-10-27, https://www.agilebusiness.org/?p=1907

### next action

**Meaning:** The one step a checkpoint names as coming next; only the claim holder records one.

### next permitted action

**Meaning:** The checkpoint's one next action, when the baseline is green, the evidence it relies on is current, every prerequisite is done, no gate is pending, and the claim names the resuming worker.

### note

**Meaning:** Text kept beside the Resume here section, such as the losing text of a resolved conflict.

**Not:** Not a wiki annotation.

### open

**Meaning:** Any status before done or cancelled.

### parent

**Meaning:** A ticket split into subtasks.

### parent close

**Meaning:** Closing a parent ticket, which the sponsor approves.

### pilot

**Meaning:** Release 1 used on the planning board, measured by the fixtures. The Release 2 evidence audit uses this repository's own tickets instead (sponsor decision, 2026-12-22).

### prerequisite

**Meaning:** A ticket another depends on.

### race

**Meaning:** Two sync runs acting at once on an item with no ticket yet.

### readiness view

**Meaning:** The report of each subtask's state, verdict and evidence before a parent close.

### Ready label

**Meaning:** The board label only the sponsor applies, which lets a ticket be claimed.

### recent activity

**Meaning:** A view of handoffs, status and priority changes and blockers in a window, read from existing history.

**Not:** Not a new log.

### release line

**Meaning:** The stages release 1 completes.

**Not:** Not a maintained version stream.

### republish

**Meaning:** Publish a new wiki snapshot at a meaningful release.

### Resume here section

**Meaning:** The checkpoint as it appears in the ticket's text in the tracker, for people to read and correct.

### resuming worker

**Meaning:** The worker that picks a ticket up in a fresh session after a handoff.

### review request

**Meaning:** A request on the board that a reviewer give a verdict on one named revision.

### revision

**Meaning:** One exact version of an artifact, named by its commit identifier.

### round trip

**Meaning:** A ticket synced to the tracker, edited there, and read back.

### same-field conflict

**Meaning:** A conflict between two parallel changes to one field of one item.

### shared record

**Meaning:** The work log kept in the repository: every item's changes, combined into its current state.

### session-end check

**Meaning:** When a session ends, every in-progress ticket that session changed must show a checkpoint from that session, or the ticket shows 'no checkpoint' and the coordinator is told (FR-032).

### should

**Meaning:** In this PRD, a requirement planned for release 2 or 3; release 1 ships without it.

**Not:** Departs from the source, which sets priority per increment and calls work outside it Won't Have this time.

**Source:** "What is MoSCoW Prioritization?", Agile Business Consortium, read 2026-10-27, https://www.agilebusiness.org/?p=1907

### smoke check

**Meaning:** A short, repeatable check named in the checkpoint that shows the baseline still works.

### snapshot

**Meaning:** Short for wiki snapshot.

**Not:** Not the line compaction writes for each item in the work log.

### spike

**Meaning:** A short, time-boxed investigation or data pull that answers an open question.

**Not:** Wider than the source, which means a technical experiment; here it also covers counting and some decisions.

**Source:** "Spike Solutions", The Art of Agile Development, 1st ed., James Shore and Shane Warden, 3 Jun 2010, https://www.jamesshore.com/v2/books/aoad1/spike_solutions

### sponsor

**Meaning:** The person who holds the budget and owns the backlog on this board, acting as product owner: approves, decides open questions, may override agents.

**Not:** Not only a distant funder; on this board the sponsor also does the product owner's work.

### stale evidence

**Meaning:** Evidence whose revision is not the ticket's current revision.

**Not:** Not wrong evidence; it is about a different revision.

### subtask

**Meaning:** A ticket delegated under a parent.

**Not:** Not the work log's 'subtask' level; any child ticket delegated under a parent counts.

### survivor

**Meaning:** The duplicate ticket that is kept; the others are collapsed into it.

### sync

**Meaning:** Push the shared record's tickets to the tracker, and bring back the Resume here section, the claim, pending gates and the artifact's newest revision.

**Not:** Not a wiki publish; that is a republish of a wiki snapshot.

### sync report

**Meaning:** What a sync run prints: fields replaced, conflicts, duplicates.

### ticket

**Meaning:** One unit of tracked work as people see it: a work item in the shared record and its copy in the tracker, kept in step by sync.

**Not:** Not two different things: when the item and its tracker copy disagree, that is a conflict, not a second ticket.

### ticket's history

**Meaning:** Every earlier checkpoint and decision on a ticket, kept with the ticket; compaction keeps it.

### tracker

**Meaning:** The team's ticket system: GitHub Issues, Jira, Azure DevOps or Linear.

### verdict

**Meaning:** A reviewer's pass or fail for one pinned revision.

**Not:** Not an approval; a verdict says whether one revision passes review.

### wiki snapshot

**Meaning:** A versioned, read-only copy of a plan or design published to the wiki.

### work log

**Meaning:** The append-only record of changes to work items, kept in the repository.

**Not:** Not a time-tracking entry, as in Jira's work log.

### worker

**Meaning:** An agent identity that holds and works tickets on the board.

### worker identity

**Meaning:** The name a worker acts under on the board, such as codex/worker2_sam.

### workflow stage

**Meaning:** A stage in a workflow definition, such as an Open Factory Spec blueprint, that a checkpoint may reference.

**Source:** Open Factory Spec blueprints, Warp, https://github.com/warpdotdev/open-factory-spec/blob/main/docs/blueprints.md

<!-- /prd-forge:details -->
