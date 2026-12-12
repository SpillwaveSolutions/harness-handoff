---
id: harness-handoff-problem-opportunity
kind: problem-opportunity
schema: prd-forge/problem-opportunity@1
title: Problem and opportunity
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 1
order: 10
score: 96
blocking: 0
graded: 2026-12-12
problems:
  - id: P-001
    statement: >-
      A worker that picks up a ticket in a fresh session cannot tell where the work stopped, which revision was checked, or what it may do next, because the ticket keeps its current fields and not the story of the work.
    who: Resuming worker
    persona: PER-001
    evidence:
      - claim: >-
          On Board #270 the handoff named 'PR #5' without a link; on the board that number is an unrelated agent introduction. The artifact was Book Harness PR #5 at 8996527ebbe14f13d8c44128c2b5e6b4d39e8a1c. The handoff then stalled on a claim mismatch.
        source: >-
          planning-board issue 270, comment 7595940367 (codex/worker2_sam), and issue 430 comment 7624861457
        as_of: 2026-12-11
      - claim: >-
          The work log records ticket changes (create, field edit, close, reopen, dependency, tracker link), not agent activity. Compaction keeps the current state of each open item and drops intermediate changes.
        source: >-
          planning-board issue 430, audit comment 7624305208, at wiki_ticket_sdd commit daa9a04
        as_of: 2026-12-11
    why_now: >-
      Rick's board now runs at least four named worker identities that hand tickets to each other (codex/worker2_sam, codex/worker__bh-270_08_12_2026, grok-build/worker1_elon, claude-code/worker1_simon), and issue 430 of 2026-12-11 asks for a handoff a fresh agent can resume from.
    cost_of_inaction: >-
      1 documented session stopped: the 2026-12-10 Book Harness handoff on planning-board issue 270 could not be routed while the claim mismatch stood. Further sessions lost to that stall were not counted.
    status_quo: >-
      The outgoing worker writes a free-text status comment; the next worker reads comments and the transcript, if any, and reconstructs the state by hand.
    desired_outcome: >-
      A fresh worker reading one ticket, with no transcript, names the exact artifact and revision, knows which evidence is current, and takes the one permitted next action or stops at a named blocker.
  - id: P-002
    statement: >-
      When several workers change the same ticket in parallel, a change to the same field by two of them is silently lost: the later one wins and nobody is told.
    who: Coordinator
    persona: PER-004
    evidence:
      - claim: >-
          In a four-worker simulation, different-field updates survived all 24 merge orders, and two different title edits silently kept the later event in all 24 of 24 orders.
        source: planning-board issue 430, audit comment 7624312342
        as_of: 2026-12-11
      - claim: >-
          Applying events in order with the last write winning is the current fold rule; a conflict is recorded only when someone logs one explicitly.
        source: >-
          wiki_ticket_sdd bin/wiki-ticket/fold.py lines 286-335 at daa9a04, read 2026-12-12
        as_of: 2026-12-12
    why_now: >-
      Issue 430 asks for a parent with four delegated subtasks as the parallel-work invariant, and Rick wants same-field last-write-wins kept in scope for this PRD.
    cost_of_inaction: >-
      A worker's decision disappears without trace; the next reader acts on a value that one of two workers never agreed to, and the loss is found, if at all, by accident.
    status_quo: >-
      Workers avoid editing the same item at once by convention, and a coordinator reconciles by reading both branches when something looks wrong.
    desired_outcome: >-
      Two different values for one field from parallel work always produce a visible conflict naming both values and their authors, and distinct-field edits always survive.
  - id: P-003
    statement: >-
      A person who edits a ticket's text in the team's tracker loses that edit at the next sync, with no report that it was replaced.
    who: Tracker reader
    persona: PER-006
    evidence:
      - claim: >-
          Syncing is one-way for a ticket's title and body: the sync does not read them back, and rebuilds the body from the work log on every push.
        source: >-
          wiki_ticket_sdd sync_dispatch.py observe_remote docstring ('title/body are not ingested', about line 1231) and adapters/github/adapter build_body (about line 187) at daa9a04, read 2026-12-12
        as_of: 2026-12-12
      - claim: >-
          The overwrite report deliberately leaves the body out of the fields it names as replaced.
        source: >-
          wiki_ticket_sdd sync_dispatch.py OVERWRITE_FIELDS (about line 559) at daa9a04, read 2026-12-12
        as_of: 2026-12-12
    why_now: >-
      Issue 430 proposes a 'Resume here' section in the ticket that people steer from their usual tracker; under today's sync rule every such tracker edit would be lost silently.
    cost_of_inaction: >-
      The sponsor's steering in the tracker is undone without notice, and the next worker resumes from the stale local text.
    status_quo: >-
      People are told not to edit tracker tickets that the work log owns; edits they make anyway are overwritten.
    desired_outcome: >-
      An edit made in the tracker either comes back into the shared record or is shown as a conflict; it is never replaced without a report.
  - id: P-004
    statement: >-
      Two workers syncing the same new ticket at the same moment can create two tracker tickets for one item, and nothing tells them in that run.
    who: Coordinator
    persona: PER-004
    evidence:
      - claim: >-
          The lookup that finds an existing ticket and the create that makes a new one are not one step; two sync runs that both see no ticket can both create one, and the tracker's search lags a create by seconds.
        source: >-
          wiki_ticket_sdd sync_dispatch.py remembered_key docstring (about lines 282-304) at daa9a04, read 2026-12-12
        as_of: 2026-12-12
      - claim: >-
          Issue 235 says one rate limit can leave four duplicate issues. That count was not observed in this pass and stays unmeasured. The issue has 0 comments.
        source: wiki_ticket_sdd GitHub issue 235, read 2026-12-12
        as_of: 2026-12-12
      - claim: >-
          On 2026-12-12, 50 runs of two syncers against the fake adapter, with a 5-second pull-visibility lag imposed because that adapter has none, each created 2 tickets for 1 item. 0 of 50 reports named both keys. GitHub was not raced.
        source: >-
          Measurement on wiki_ticket_sdd 3898aa81, 2026-12-12. See section 3, Q-009.
        as_of: 2026-12-12
    why_now: >-
      Parallel delegation in issue 430 multiplies the number of sync runs running at once.
    cost_of_inaction: >-
      Under an imposed 5-second visibility lag, 50 of 50 two-syncer runs on 2026-12-12 created 1 extra ticket and the report named neither key. How many duplicates issue 235 actually left is unmeasured.
    status_quo: >-
      A marker in each ticket lets later runs find the survivor; existing duplicates stay until someone runs the duplicate collapse by hand.
    desired_outcome: >-
      A duplicate created by a race is reported in the same run, with both links and which one survives.
  - id: P-005
    statement: >-
      A ticket can be closed, or an approval carried forward, without evidence for the revision that was actually closed or approved.
    who: Reviewer
    persona: PER-005
    evidence:
      - claim: >-
          One closing comment on a wiki_ticket_sdd issue lists what shipped and nine new tests; another says only 'done'.
        source: >-
          wiki_ticket_sdd issue 13 comment 5010908549 and issue 425 comment 5744843890, cited in planning-board issue 430 audit comment 7624305208
        as_of: 2026-12-11
      - claim: >-
          Issue 430 requires that a green baseline at an unchanged workflow stage still cannot carry forward approval for a changed revision.
        source: >-
          planning-board issue 430 body, 'Add cold-start acceptance cases'
        as_of: 2026-12-11
    why_now: >-
      Independent review on pinned revisions is already the board's practice (issue 96 and PR 117); the handoff record must not undo it.
    cost_of_inaction: >-
      Work is reported done that nobody verified at that revision, and a resumed worker repeats or skips checks.
    status_quo: >-
      Reviewers pin revisions in their comments by hand; nothing ties evidence or approval to a revision in the ticket.
    desired_outcome: >-
      Every closure of an item with acceptance criteria cites evidence for the revision closed, and an approval never appears to cover a later revision.
  - id: P-006
    statement: >-
      Feedback a person leaves on a published wiki snapshot of a plan or design has no route back into the source, and can vanish at the next sync.
    who: Sponsor
    persona: PER-003
    evidence:
      - claim: >-
          The publisher tracks versions and page hashes, but no workflow turns a wiki note into a reviewed change or carries unresolved notes across a publish.
        source: >-
          planning-board issue 430, audit comment 7624312342, citing plugin/skills/wiki-publish/SKILL.md lines 15-35 at daa9a04
        as_of: 2026-12-11
    why_now: >-
      Issue 430 asks that wiki annotations become review input with a defined acknowledgement and carry-forward.
    cost_of_inaction: >-
      The sponsor repeats the same feedback each release, or stops giving it on the wiki.
    status_quo: >-
      Feedback is given in chat or on the board ticket instead of on the page it is about.
    desired_outcome: >-
      Each annotation is acknowledged, answered by an accepted or declined change, and stays visible until it is resolved.
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  next: { id: harness-handoff-customer-market, kind: customer-market, path: ./02-customer-market.md, title: "Target customer and market" }
---

# Problem and opportunity

Six problems, each with dated, sourced evidence. P-001 is the handoff itself; P-002 to P-004 are ways parallel work and the tracker lose changes; P-005 is completion without evidence; P-006 is lost wiki feedback.

| ID | Who | Problem |
| --- | --- | --- |
| P-001 | PER-001 ResumingWorker | A worker that picks up a ticket in a fresh session cannot tell where the work stopped, which revision was checked, or what it may do next, because the ticket keeps its current fields and not the story of the work. |
| P-002 | PER-004 Coordinator | When several workers change the same ticket in parallel, a change to the same field by two of them is silently lost: the later one wins and nobody is told. |
| P-003 | PER-006 TrackerReader | A person who edits a ticket's text in the team's tracker loses that edit at the next sync, with no report that it was replaced. |
| P-004 | PER-004 Coordinator | Two workers syncing the same new ticket at the same moment can create two tracker tickets for one item, and nothing tells them in that run. |
| P-005 | PER-005 Reviewer | A ticket can be closed, or an approval carried forward, without evidence for the revision that was actually closed or approved. |
| P-006 | PER-003 Sponsor | Feedback a person leaves on a published wiki snapshot of a plan or design has no route back into the source, and can vanish at the next sync. |

## P-001 — Resuming worker

This is the handoff problem itself. The Book Harness case is the worked example and becomes the acceptance fixture.

## P-002 — Coordinator

Kept in scope at Rick's direction even though the three upstream fixes land first.

## P-003 — Tracker reader

New finding from the 2026-12-12 code reading; not in the original audit comments.

## P-004 — Coordinator

Non-atomic create stays in scope at Rick's direction; the PRD asks for detection and report, not a guarantee the tracker cannot give.

## P-005 — Reviewer

Covers both evidence-free closure and stale approval.

## P-006 — Sponsor

Release 3 work; see section 13.

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### P-001

**Statement:** A worker that picks up a ticket in a fresh session cannot tell where the work stopped, which revision was checked, or what it may do next, because the ticket keeps its current fields and not the story of the work.

**Who:** Resuming worker

**Persona:** PER-001

**Evidence:**

- **Claim:** On Board #270 the handoff named 'PR #5' without a link; on the board that number is an unrelated agent introduction. The artifact was Book Harness PR #5 at 8996527ebbe14f13d8c44128c2b5e6b4d39e8a1c. The handoff then stalled on a claim mismatch.
  - **Source:** planning-board issue 270, comment 7595940367 (codex/worker2_sam), and issue 430 comment 7624861457
  - **As of:** 2026-12-11
- **Claim:** The work log records ticket changes (create, field edit, close, reopen, dependency, tracker link), not agent activity. Compaction keeps the current state of each open item and drops intermediate changes.
  - **Source:** planning-board issue 430, audit comment 7624305208, at wiki_ticket_sdd commit daa9a04
  - **As of:** 2026-12-11

**Why now:** Rick's board now runs at least four named worker identities that hand tickets to each other (codex/worker2_sam, codex/worker__bh-270_08_12_2026, grok-build/worker1_elon, claude-code/worker1_simon), and issue 430 of 2026-12-11 asks for a handoff a fresh agent can resume from.

**Cost of inaction:** 1 documented session stopped: the 2026-12-10 Book Harness handoff on planning-board issue 270 could not be routed while the claim mismatch stood. Further sessions lost to that stall were not counted.

**Status quo:** The outgoing worker writes a free-text status comment; the next worker reads comments and the transcript, if any, and reconstructs the state by hand.

**Desired outcome:** A fresh worker reading one ticket, with no transcript, names the exact artifact and revision, knows which evidence is current, and takes the one permitted next action or stops at a named blocker.

### P-002

**Statement:** When several workers change the same ticket in parallel, a change to the same field by two of them is silently lost: the later one wins and nobody is told.

**Who:** Coordinator

**Persona:** PER-004

**Evidence:**

- **Claim:** In a four-worker simulation, different-field updates survived all 24 merge orders, and two different title edits silently kept the later event in all 24 of 24 orders.
  - **Source:** planning-board issue 430, audit comment 7624312342
  - **As of:** 2026-12-11
- **Claim:** Applying events in order with the last write winning is the current fold rule; a conflict is recorded only when someone logs one explicitly.
  - **Source:** wiki_ticket_sdd bin/wiki-ticket/fold.py lines 286-335 at daa9a04, read 2026-12-12
  - **As of:** 2026-12-12

**Why now:** Issue 430 asks for a parent with four delegated subtasks as the parallel-work invariant, and Rick wants same-field last-write-wins kept in scope for this PRD.

**Cost of inaction:** A worker's decision disappears without trace; the next reader acts on a value that one of two workers never agreed to, and the loss is found, if at all, by accident.

**Status quo:** Workers avoid editing the same item at once by convention, and a coordinator reconciles by reading both branches when something looks wrong.

**Desired outcome:** Two different values for one field from parallel work always produce a visible conflict naming both values and their authors, and distinct-field edits always survive.

### P-003

**Statement:** A person who edits a ticket's text in the team's tracker loses that edit at the next sync, with no report that it was replaced.

**Who:** Tracker reader

**Persona:** PER-006

**Evidence:**

- **Claim:** Syncing is one-way for a ticket's title and body: the sync does not read them back, and rebuilds the body from the work log on every push.
  - **Source:** wiki_ticket_sdd sync_dispatch.py observe_remote docstring ('title/body are not ingested', about line 1231) and adapters/github/adapter build_body (about line 187) at daa9a04, read 2026-12-12
  - **As of:** 2026-12-12
- **Claim:** The overwrite report deliberately leaves the body out of the fields it names as replaced.
  - **Source:** wiki_ticket_sdd sync_dispatch.py OVERWRITE_FIELDS (about line 559) at daa9a04, read 2026-12-12
  - **As of:** 2026-12-12

**Why now:** Issue 430 proposes a 'Resume here' section in the ticket that people steer from their usual tracker; under today's sync rule every such tracker edit would be lost silently.

**Cost of inaction:** The sponsor's steering in the tracker is undone without notice, and the next worker resumes from the stale local text.

**Status quo:** People are told not to edit tracker tickets that the work log owns; edits they make anyway are overwritten.

**Desired outcome:** An edit made in the tracker either comes back into the shared record or is shown as a conflict; it is never replaced without a report.

### P-004

**Statement:** Two workers syncing the same new ticket at the same moment can create two tracker tickets for one item, and nothing tells them in that run.

**Who:** Coordinator

**Persona:** PER-004

**Evidence:**

- **Claim:** The lookup that finds an existing ticket and the create that makes a new one are not one step; two sync runs that both see no ticket can both create one, and the tracker's search lags a create by seconds.
  - **Source:** wiki_ticket_sdd sync_dispatch.py remembered_key docstring (about lines 282-304) at daa9a04, read 2026-12-12
  - **As of:** 2026-12-12
- **Claim:** Issue 235 says one rate limit can leave four duplicate issues. That count was not observed in this pass and stays unmeasured. The issue has 0 comments.
  - **Source:** wiki_ticket_sdd GitHub issue 235, read 2026-12-12
  - **As of:** 2026-12-12
- **Claim:** On 2026-12-12, 50 runs of two syncers against the fake adapter, with a 5-second pull-visibility lag imposed because that adapter has none, each created 2 tickets for 1 item. 0 of 50 reports named both keys. GitHub was not raced.
  - **Source:** Measurement on wiki_ticket_sdd 3898aa81, 2026-12-12. See section 3, Q-009.
  - **As of:** 2026-12-12

**Why now:** Parallel delegation in issue 430 multiplies the number of sync runs running at once.

**Cost of inaction:** Under an imposed 5-second visibility lag, 50 of 50 two-syncer runs on 2026-12-12 created 1 extra ticket and the report named neither key. How many duplicates issue 235 actually left is unmeasured.

**Status quo:** A marker in each ticket lets later runs find the survivor; existing duplicates stay until someone runs the duplicate collapse by hand.

**Desired outcome:** A duplicate created by a race is reported in the same run, with both links and which one survives.

### P-005

**Statement:** A ticket can be closed, or an approval carried forward, without evidence for the revision that was actually closed or approved.

**Who:** Reviewer

**Persona:** PER-005

**Evidence:**

- **Claim:** One closing comment on a wiki_ticket_sdd issue lists what shipped and nine new tests; another says only 'done'.
  - **Source:** wiki_ticket_sdd issue 13 comment 5010908549 and issue 425 comment 5744843890, cited in planning-board issue 430 audit comment 7624305208
  - **As of:** 2026-12-11
- **Claim:** Issue 430 requires that a green baseline at an unchanged workflow stage still cannot carry forward approval for a changed revision.
  - **Source:** planning-board issue 430 body, 'Add cold-start acceptance cases'
  - **As of:** 2026-12-11

**Why now:** Independent review on pinned revisions is already the board's practice (issue 96 and PR 117); the handoff record must not undo it.

**Cost of inaction:** Work is reported done that nobody verified at that revision, and a resumed worker repeats or skips checks.

**Status quo:** Reviewers pin revisions in their comments by hand; nothing ties evidence or approval to a revision in the ticket.

**Desired outcome:** Every closure of an item with acceptance criteria cites evidence for the revision closed, and an approval never appears to cover a later revision.

### P-006

**Statement:** Feedback a person leaves on a published wiki snapshot of a plan or design has no route back into the source, and can vanish at the next sync.

**Who:** Sponsor

**Persona:** PER-003

**Evidence:**

- **Claim:** The publisher tracks versions and page hashes, but no workflow turns a wiki note into a reviewed change or carries unresolved notes across a publish.
  - **Source:** planning-board issue 430, audit comment 7624312342, citing plugin/skills/wiki-publish/SKILL.md lines 15-35 at daa9a04
  - **As of:** 2026-12-11

**Why now:** Issue 430 asks that wiki annotations become review input with a defined acknowledgement and carry-forward.

**Cost of inaction:** The sponsor repeats the same feedback each release, or stops giving it on the wiki.

**Status quo:** Feedback is given in chat or on the board ticket instead of on the page it is about.

**Desired outcome:** Each annotation is acknowledged, answered by an accepted or declined change, and stays visible until it is resolved.

<!-- /prd-forge:details -->
