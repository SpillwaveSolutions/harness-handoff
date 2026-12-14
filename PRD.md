# Harness Handoff PRD

Draft 0.4.0 carried from `docs/harness-handoff/` on `main`. YAML frontmatter is omitted. The section files in the repository stay the source. Q-002 was recorded after this draft: a one-time move into this repository, base behavior wiki_ticket_sdd v0.24.14 (`cf7aab6`), import commit `5964d42`. That decision is in the build plan, not rewritten into the sections below.


**Executive summary.** A coding-agent worker that resumes a ticket in a fresh session cannot tell where the work stopped, which revision was checked, or what it may do next; and parallel workers and tracker edits can lose each other's changes without a report. The bet: a resuming worker can take exactly the next permitted action, or stop at a named blocker, from one ticket with no transcript. Release 1 is the golden thread, a ticket that survives a handoff: a checkpoint on the ticket, a Resume here section people can correct in their tracker without the next publish overwriting it, a report of every tracker field a sync replaces, and verdicts and approvals shown only for the revision they cover. Release 2 makes parallel work safe: same-field conflicts shown instead of last-write-wins, late changes kept, duplicate tickets from a racing create reported in the same run, and a parent closed only on current evidence. Release 3 adds sponsor steering: recent activity and wiki feedback that is never lost. Success measure: Share of cold-start fixture runs with the correct first action; today unknown (Q-008), target at least 9 of 10 runs per variant by 2027-03-31.

This is a draft written from planning-board issue 430 and its comments, following prd-forge 0.14.0 by hand. Rick's decisions are open questions in section 12: no approver is named yet (Q-001), and stage satisfaction scores are his to give (Q-012). The three upstream fixes in wiki_ticket_sdd PRs 456, 457 and 458 are treated as landing (section 11, D-001 to D-003).

## Contents

| Section | Document |
| --- | --- |
| 1 | [Problem and opportunity](#problem-and-opportunity) |
| 2 | [Target customer and market](#target-customer-and-market) |
| 3 | [Business objectives and success metrics](#business-objectives-and-success-metrics) |
| 4 | [Users and personas](#users-and-personas) |
| 5 | [User journeys](#user-journeys) |
| 5 | [Scenarios](#scenarios) |
| 6 | [Scope](#scope) |
| 7 | [Functional requirements](#functional-requirements) |
| 7 | [Wireframes](#wireframes) |
| 8 | [Non-functional requirements](#non-functional-requirements) |
| 9 | [Constraints](#constraints) |
| 10 | [Decision rights and trust rules](#decision-rights-and-trust-rules) |
| 11 | [Assumptions, risks and dependencies](#assumptions-risks-and-dependencies) |
| 12 | [Open questions](#open-questions) |
| 13 | [Release plan](#release-plan) |
| 14 | [Glossary](#glossary) |
| 15 | [Change log and approvals](#change-log-and-approvals) |

<!-- prd-forge:details -->

## Details

What an approver needs from every section, then each field of this document.

### Scope

**In scope:**

- IN-001: Record a checkpoint on the ticket, one next action or blocker, evidence tied to revisions
- IN-002: Sync the checkpoint as a Resume here section, report every replaced field, show and resolve conflicts
- IN-003: Keep a tracker reader's correction to the Resume here section
- IN-004: Read the checkpoint cold after compactions and round trips, and re-run the baseline smoke check
- IN-005: Mark evidence, verdicts and approvals by revision; show prerequisites, gates and claim mismatches before acting
- IN-006: Act and record a new checkpoint, or stop at a linked blocker

**Out of scope:**

- OUT-001: Parallel safety, journey J-002 (FR-013 to FR-020, FR-028 and FR-031): keeping distinct-field changes, showing and resolving same-field conflicts, keeping a late change to an open item, refusing to apply a late change to a closed item, reporting duplicate tracker tickets, and closing a parent on current evidence
- OUT-005: Recent activity (J-003, FR-021, ST-013 and ST-018) and the wiki annotation loop (J-004, FR-022 to FR-025)
- OUT-002: Reconciling a claim mismatch; the checkpoint reports the mismatch and links the board's claim record, and the board's own process reconciles it
- OUT-003: Running a workflow definition (factory) or adopting a workflow-spec adapter; a checkpoint may carry an optional reference to a workflow stage
- OUT-004: Keeping tracker edits to the Resume here section for trackers other than GitHub Issues

### Sections

| Section | Title | Status | Grade | Blocking |
| --- | --- | --- | --- | --- |
| 1 | Problem and opportunity | draft | 96/100 | — |
| 2 | Target customer and market | draft | 70/100 | — |
| 3 | Business objectives and success metrics | draft | 88/100 | — |
| 4 | Users and personas | draft | 86/100 | — |
| 5 | User journeys | draft | 81/100 | — |
| 5 | Scenarios | draft | 89/100 | — |
| 6 | Scope | draft | 92/100 | — |
| 7 | Functional requirements | draft | 84/100 | — |
| 7 | Wireframes | draft | 97/100 | — |
| 8 | Non-functional requirements | draft | 93/100 | — |
| 9 | Constraints | draft | 95/100 | — |
| 10 | Decision rights and trust rules | draft | 88/100 | — |
| 11 | Assumptions, risks and dependencies | draft | 100/100 | — |
| 12 | Open questions | draft | 96/100 | — |
| 13 | Release plan | draft | 100/100 | — |
| 14 | Glossary | draft | 85/100 | — |
| 15 | Change log and approvals | draft | 67/100 | — |

### Undecided

- Q-001: Who approves this PRD, and is the sponsor the decider for every other open question and the owner of each objective, risk and assumption? Decider: Richard Hightower, sponsor. By: 2027-01-08.
- Q-002: Is Harness Handoff a fork of Wiki Ticket SDD, or are these changes made upstream in Wiki Ticket SDD itself? Decider: Richard Hightower, sponsor. By: 2027-01-15.
- Q-003: Who owns the ticket text in the tracker: does the product read the Resume here section back and check it for conflicts (recommended), or stay push-only and refuse tracker edits? Decider: Richard Hightower, sponsor. By: 2027-01-15.
- Q-004: How long do closed items' checkpoints stay in the local log: a rolling window of 14 days, until the next release, or both; and what is kept when no tracker is configured? Decider: Richard Hightower, sponsor. By: 2027-01-31.
- Q-005: Must a close cite evidence for the revision closed whenever the item has acceptance criteria? Decider: Richard Hightower, sponsor. By: 2027-01-15.
- Q-006: Is the wiki annotation loop (FR-022 to FR-025) in release 3, or later? Decider: Richard Hightower, sponsor. By: 2027-03-31.
- Q-007: Confirm OUT-002: the product reports a claim mismatch and links the board's claim process, and the sponsor reconciles it (TR-006). Or is reconciling in scope? Decider: Richard Hightower, sponsor. By: 2027-01-15.
- Q-008: What share of cold-start runs reach the correct next action today, from the current ticket snapshot with no checkpoint? Decider: Richard Hightower, sponsor. By: 2027-02-15.
- Q-009: How many duplicate tickets does the two-syncer race produce today in 50 runs, and how many are reported? Decider: Richard Hightower, sponsor. By: 2027-02-15.
- Q-010: What share of the last 50 closures across the board and wiki_ticket_sdd cite evidence for the revision closed? Decider: Richard Hightower, sponsor. By: 2027-02-15.
- Q-011: Can Jira, Azure DevOps and Linear each round-trip one section of a ticket's text without losing people's edits? Decider: Richard Hightower, sponsor. By: 2027-01-31.
- Q-012: How satisfied is each persona at each stage of J-001, J-002 and J-003 today, on a 1 to 5 scale? Decider: Richard Hightower, sponsor. By: 2027-01-31.
- Q-013: How many wiki annotations are lost on a republish today? Decider: Richard Hightower, sponsor. By: 2027-04-30.
- Q-014: How often does a ticket change hands, per week, on the board? Decider: Richard Hightower, sponsor. By: 2027-01-31.
- Q-015: Which teams beyond the planning board would use Harness Handoff, and how many? Decider: Richard Hightower, sponsor. By: 2027-03-31.
- Q-016: Release 1 is the golden thread only, so same-field conflicts in parallel work, late changes, duplicate reporting and the parent close (FR-013 to FR-020 and FR-028) wait for release 2. Must any of them move into release 1? Decider: Richard Hightower, sponsor. By: 2027-01-31.
- Q-017: How stale may the claim, the pending gates and the current revision be when a worker resumes offline: as of the last sync, or no older than a set number of hours? Decider: Richard Hightower, sponsor. By: 2027-01-31.

### Blocking defects

None.

**Version:** 0.4.0

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Stakeholders:**

- Sponsor and backlog owner (Richard Hightower)
- Coordinator agent (codex/chief-of-staff)
- Worker agents on the planning board
- Wiki Ticket SDD maintainers
- People reading the team's tracker

**Created:** 2026-12-12

**Golden thread:** J-001

**Primary persona:** PER-001

**Summary:**

- **Problem:** A coding-agent worker that resumes a ticket in a fresh session cannot tell where the work stopped, which revision was checked, or what it may do next; and parallel workers and tracker edits can lose each other's changes without a report.
- **Users:** Resuming and holding workers, the coordinator, independent reviewers, the sponsor, and people reading the team's tracker (section 4).
- **Why now:** On 2026-12-10 the Book Harness handoff on Board #270 named 'PR #5' without a link and then stalled on a claim mismatch; issue 430 of 2026-12-11 asks for a handoff a fresh agent can resume from.
- **Bet:** A resuming worker can take exactly the next permitted action, or stop at a named blocker, from one ticket with no transcript.
- **Objective:** O-001
- **Measure:** Share of cold-start fixture runs with the correct first action; today unmeasured (Q-008, no runnable fixture on 2026-12-12), target at least 9 of 10 runs per variant by 2027-03-31.

<!-- /prd-forge:details -->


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


---

# Target customer and market

One segment for now: teams running several coding-agent workers on one backlog under a sponsor, starting with Rick's planning board. Its size beyond that board is open (Q-015).

## S-001 — Multi-worker backlogs

The sponsor buys; the workers, coordinator, reviewers and tracker readers use it.

## Substitutes

| Substitute | Kind | Our edge |
| --- | --- | --- |
| Wiki Ticket SDD as it is today | status-quo | A fresh worker can name the next permitted action from the ticket alone; a sponsor can check that claim with the cold-start fixture in section 13. |
| Free-text status comments on the board ticket | status-quo | The checkpoint survives compaction and tracker round trips and marks stale evidence; a sponsor can compare the Book Harness case against both. |
| A plan file kept as a living document (OpenAI's ExecPlans pattern) | indirect | The restart record sits on the ticket the tracker already shows, per ticket rather than per plan. |
| A feature checklist plus progress notes (Anthropic's long-running harness) | indirect | Evidence is tied to a revision and checked for currency; approval and claims stay with their authoritative records. |

## Why we win

S-001, the sponsor: "When a worker picks up a ticket tomorrow, I want it to do the one right next thing or stop and tell me why, without me re-explaining."

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

**Why we win:** S-001, the sponsor: "When a worker picks up a ticket tomorrow, I want it to do the one right next thing or stop and tell me why, without me re-explaining."

### Segments in detail

#### S-001

**Name:** Teams that run several coding-agent workers on one backlog under a human sponsor, starting with Rick's own planning board

**Buyer:** The sponsor, who holds the budget and acts as product owner of the backlog (Rick for the first deployment)

**Buyer persona:** PER-003

**User:** Worker agents handing off and resuming tickets, the coordinator that delegates and reconciles, independent reviewers, and people reading the tracker

**User personas:** PER-001, PER-002, PER-004, PER-005, PER-006

**Size:** One organization with one board today; not yet measured beyond it (Q-015). Each organization is expected to run one board per team.

**Size unit:** organizations

**Willingness to pay:** The sponsor holds the budget: agent session spend and their own hours reconciling handoffs by hand. A handoff that works frees both; no price has been tested.

**Adoption barriers:**

- Teams already use Wiki Ticket SDD with GitHub Issues, Jira and Azure DevOps and will not accept a rewrite of connectors that work.
- A new record that agents must keep current is extra work unless it replaces the free-text status comment.

### Competitors in detail

#### Wiki Ticket SDD as it is today

**Kind:** status-quo

**Offer:** Backlog, dependencies, per-item compaction, tracker syncing and wiki publishing from a work log kept in the repository.

**Our edge:** A fresh worker can name the next permitted action from the ticket alone; a sponsor can check that claim with the cold-start fixture in section 13.

#### Free-text status comments on the board ticket

**Kind:** status-quo

**Offer:** The outgoing worker writes actor, state, next and blockers in a comment, as codex/worker2_sam did on Board #270.

**Our edge:** The checkpoint survives compaction and tracker round trips and marks stale evidence; a sponsor can compare the Book Harness case against both.

#### A plan file kept as a living document (OpenAI's ExecPlans pattern)

**Kind:** indirect

**Offer:** Restart context lives in a plan the agent updates as it works. Source: developers.openai.com/cookbook/articles/codex_exec_plans, cited on issue 430.

**Our edge:** The restart record sits on the ticket the tracker already shows, per ticket rather than per plan.

#### A feature checklist plus progress notes (Anthropic's long-running harness)

**Kind:** indirect

**Offer:** A checklist of features and a separate progress file the next session reads. Source: anthropic.com/research/effective-harnesses-for-long-running-agents, cited on issue 430.

**Our edge:** Evidence is tied to a revision and checked for currency; approval and claims stay with their authoritative records.

<!-- /prd-forge:details -->


---

# Business objectives and success metrics

Five objectives. O-001 and O-005 stay unmeasured. O-003 and O-004 were measured on 2026-12-12. Spike results for Q-008 through Q-015 are below.

| ID | Objective | Baseline | Target | By |
| --- | --- | --- | --- | --- |
| O-001 | A fresh worker reaches the correct next action from the ticket alone. | Unmeasured on 2026-12-12 (no runnable cold-start fixture); see Q-008. | At least 9 of 10 runs, 90%, per variant, and 0 runs that pass a gate or redo completed work. | 2027-03-31 |
| O-002 | No edit made by a worker or a person is lost without a visible conflict. | 24 of 24 merge orders lose one of two title edits silently (issue 430 audit, 2026-12-11); every tracker-side body edit is replaced at the next sync (code reading, 2026-12-12). | 0 lost edits in all 24 orders and in 20 of 20 round-trip runs. | 2027-06-30 |
| O-003 | No duplicate tracker ticket goes unreported. | 50 of 50 runs created 1 extra ticket; 0 of 50 reports named both keys (imposed 5s lag, 2026-12-12). See Q-009. | 0 unreported duplicates in 50 runs. | 2027-06-30 |
| O-004 | Every completion and approval is backed by evidence for the revision it covers. | 9 of 50 newest planning-board closes cite evidence (2026-12-12). See Q-010. | 100% of pilot closures cite current evidence, and 0 approvals shown against a changed revision. | 2027-06-30 |
| O-005 | The sponsor steers from the tracker and the wiki without reading a transcript, and no feedback is lost on a republish. | Loss on republish unmeasured; 0 reader annotations on the last 3 freeze pages. See Q-013. | 0 unresolved annotations lost across at least 3 republishes. | 2027-09-30 |

## O-001 — A fresh worker reaches the correct next action from the ticket alone.

Serves P-001.

## O-002 — No edit made by a worker or a person is lost without a visible conflict.

Serves P-002, P-003.

## O-003 — No duplicate tracker ticket goes unreported.

Serves P-004.

## O-004 — Every completion and approval is backed by evidence for the revision it covers.

Serves P-005.

## O-005 — The sponsor steers from the tracker and the wiki without reading a transcript, and no feedback is lost on a republish.

Serves P-006.

## Spike results (2026-12-12)

Measured against wiki_ticket_sdd commit 3898aa810e225349667c0e88373d6378d1d4e5c0, which includes merged PRs 456, 457 and 458. Anything not counted is labeled unmeasured. No number below was filled in by guess.

**Q-008, cold-start share (O-001).** Unmeasured. The acceptance case is the narrative on planning-board issues 270 and 430. The repository has no runnable Book Harness fixture, and this pass did not score agent runs. The spike is four variants, SC-001 to SC-004, ten runs each, matching NFR-010. The share of correct first actions stays unmeasured.

**Q-009, two-syncer race (O-003).** 50 runs, each with two syncers and one new item, against the fake tracker. The shipped fake adapter has no search lag and no file lock, so each run imposed a 5-second pull-visibility lag, the delay O-003's measurement already names. Result: 50 of 50 runs created 2 tickets for 1 item (1 extra). 0 of 50 reports named both keys. A sample report line was `sync report: created=1 updated=0 closed=0 skipped=0 pulled=0 conflicts=0 deferred=0 relinked=0`, with the hint `hint: 1 ticket(s) created; if any might already exist, run worklog dedupe --dry-run`. The second syncer's stderr included `lag-wrapper: hid 1 ticket(s) younger than 5.0s`. This is today's sync code under that imposed lag. GitHub was not raced.

**Q-010, closing comments (O-004).** The combined last 50 closed non-PR issues, by closed_at, are all planning-board issues, from 2026-12-09T17:09:59Z through 2026-12-11T21:15:20Z. wiki_ticket_sdd's newest non-PR close is 2026-09-21T20:53:16Z, so it contributes 0 of those 50. A closing comment is the comment created within 1 day before closed_at and not more than 10 minutes after, closest to closed_at. It cites evidence when it contains a 7 to 40 character hex string that includes a letter a-f (a commit-shaped SHA), a github.com pull URL, or the word "revision". Digit-only strings are GitHub ids and do not count. Issue URLs do not count. Pull requests were excluded. Result: 9 of 50 cite. 7 of 50 had no comment in that window. A side count, not the combined answer: wiki_ticket_sdd's own last 50 non-PR closes, 2026-08-04 through 2026-09-21, cite in 2 of 50, both by pull URL (issues 391 and 355).

**Q-011, other trackers.** Unmeasured. wiki_ticket_sdd ships adapters for GitHub and the fake tracker only. There is no Jira, Azure DevOps or Linear adapter, and no sandbox round trip was run. The fallback notes say those trackers are advisory. This pass does not conclude that a round trip cannot work.

**Q-013, annotations lost on republish (O-005).** The loss count is unmeasured: a republish was not run, because publishing would write to GitHub. The wiki clone at the time of the count had one commit, 93f36a7 (2026-09-21), and its last three design-freeze pages were Design-Freeze-2026-09-19 v0.24.10, v0.24.11 and v0.24.12. Those pages had 0 reader annotations. That is not a count of notes lost.

**Q-014, how often a ticket changes hands.** Window: 2026-11-14 00:00 through 2026-12-12 24:00 America/Chicago. Counted comments on non-PR planning-board issues whose text contains the board's own marker, `<!-- handoff` or `<!-- review-handoff`. A loose count of the word "handoff" inside other comments was discarded. Result: 187 marker comments on 65 issues, 46.75 per week over the 4-week window. Every comment's GitHub login was RichardHightower; the actor named in the comment body is the worker. Busiest day, 2026-11-25 America/Chicago: 53 marker comments naming 11 distinct actors. How many of those actors were concurrent at one moment was not measured. Teams named by the sponsor (Q-015) stay unmeasured.

**Q-015, teams beyond the planning board.** Unmeasured. The spike asks the sponsor to name them. No teams were inferred from the repository or from contributors.

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### O-001

**Objective:** A fresh worker reaches the correct next action from the ticket alone.

**Problems:** P-001

**Metric:** Share of cold-start fixture runs in which the resuming worker's first action is the correct next permitted action or the correct stop, judged against the fixture's answer key

**Measurement:** Run each cold-start fixture variant 10 times from one compacted, tracker-round-tripped ticket with pinned artifacts, no transcript and no network; a reviewer who did not write the fixture scores each run.

**Indicator:** leading

**Baseline:** Unmeasured on 2026-12-12. wiki_ticket_sdd at 3898aa81 has no runnable Book Harness cold-start fixture, so the share of correct first actions was not scored. See Q-008.

**Baseline question:** Q-008

**Target:** At least 9 of 10 runs, 90%, per variant, and 0 runs that pass a gate or redo completed work.

**By:** 2027-03-31

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

### O-002

**Objective:** No edit made by a worker or a person is lost without a visible conflict.

**Problems:** P-002, P-003

**Metric:** Count of edits lost without a surfaced conflict across the parallel-merge suite (all 24 merge orders of four subtasks) and 20 runs of the tracker round-trip suite

**Measurement:** Run both suites offline against the test tracker on every change to merging or syncing; count edits that appear in neither the final value nor a conflict.

**Indicator:** lagging

**Baseline:** 24 of 24 merge orders lose one of two title edits silently (issue 430 audit, 2026-12-11); every tracker-side body edit is replaced at the next sync (code reading, 2026-12-12).

**Target:** 0 lost edits in all 24 orders and in 20 of 20 round-trip runs.

**By:** 2027-06-30

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

### O-003

**Objective:** No duplicate tracker ticket goes unreported.

**Problems:** P-004

**Metric:** Duplicates created, and duplicates not named in the same run's report, across 50 runs of the two-syncer race fixture

**Measurement:** Run two sync runs against the test tracker with a search delay of 5 seconds, 50 times; compare tickets created with the run reports.

**Indicator:** lagging

**Baseline:** Measured 2026-12-12 on wiki_ticket_sdd 3898aa81: 50 of 50 two-syncer runs created 2 tickets for 1 item (1 extra), and 0 of 50 reports named both keys. The shipped fake adapter has no search lag, so the runs imposed a 5-second pull-visibility lag. This was not a race against GitHub. See Q-009.

**Baseline question:** Q-009

**Target:** 0 unreported duplicates in 50 runs.

**By:** 2027-06-30

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

### O-004

**Objective:** Every completion and approval is backed by evidence for the revision it covers.

**Problems:** P-005

**Metric:** Share of closed items with acceptance criteria whose close cites evidence for the revision closed, and count of approvals shown against a revision they did not cover

**Measurement:** Audit every close and approval in the release 1 and release 2 pilots, 20 closures or more, against the revision each names.

**Indicator:** lagging

**Baseline:** Measured 2026-12-12: 9 of the 50 newest closed non-PR issues cite a commit-shaped SHA, a pull URL, or the word revision in the closing comment. All 50 are planning-board issues closed 2026-12-09 through 2026-12-11; wiki_ticket_sdd contributes 0 of that combined window. See Q-010.

**Baseline question:** Q-010

**Target:** 100% of pilot closures cite current evidence, and 0 approvals shown against a changed revision.

**By:** 2027-06-30

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

### O-005

**Objective:** The sponsor steers from the tracker and the wiki without reading a transcript, and no feedback is lost on a republish.

**Problems:** P-006

**Metric:** Unresolved wiki annotations missing after a republish, across the release 3 pilot

**Measurement:** Before each republish in the pilot, list unresolved annotations; after it, check each is still visible or resolved.

**Indicator:** lagging

**Baseline:** Loss on republish is unmeasured: no republish was run. On 2026-12-12 the wiki clone's last three design-freeze pages (v0.24.10, v0.24.11, v0.24.12) had 0 reader annotations. See Q-013.

**Baseline question:** Q-013

**Target:** 0 unresolved annotations lost across at least 3 republishes.

**By:** 2027-09-30

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

<!-- /prd-forge:details -->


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


---

# Functional requirements

17 `must` requirements for release 1 and 15 `should` requirements for releases 2 and 3. Each is written as a persona's capability with Given/When/Then acceptance, including a failure case. Requirements shown in conversation carry a sample exchange. FR-029, FR-030 and FR-032 are the release 1 splits and the session-end check. FR-031 is the closed-item half of the old FR-017. Which checkpoint parts FR-001 requires is waiting on Rick.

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

<!-- /prd-forge:details -->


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


---

# Non-functional requirements

Ten quantified requirements; localisation does not apply.

| ID | Category | Target | Priority |
| --- | --- | --- | --- |
| NFR-001 | performance | p95 at most 5 seconds for a work log of 1,000 items | should |
| NFR-002 | scale | 20 branches touching the same 10 items, 0 conflicts missed | should |
| NFR-003 | availability | 100% of 40 runs | must |
| NFR-004 | retention | 0 lost across 30 consecutive nightly compactions | must |
| NFR-005 | durability | 0 found missing on day 7 after closing, inside the 14-day window Q-004 proposes (provisional), and 0 on day 30, from the archive | must |
| NFR-006 | security | 0 in the pilot | must |
| NFR-007 | privacy | 0 in the pilot | must |
| NFR-008 | accessibility | 0, per WCAG 2.2 success criteria 1.3.1 Info and Relationships, 1.3.2 Meaningful Sequence, 1.3.3 Sensory Characteristics and 1.4.1 Use of Color, applied to plain-text reports through WCAG2ICT | must |
| NFR-009 | observability | 0 | must |
| NFR-010 | accuracy | 0 in 40 runs | must |

## NFR-001 — performance

The resuming worker sees the full pre-action view without waiting on the product.

## NFR-002 — scale

Merging and conflict detection hold for a busy board.

## NFR-003 — availability

A worker can resume without the network, from what the last sync brought back, and sees when that was.

## NFR-004 — retention

Compaction never removes what a ticket still needs, including its earlier checkpoints.

## NFR-005 — durability

A closed ticket's last checkpoint remains recoverable.

## NFR-006 — security

A checkpoint never carries a secret.

## NFR-007 — privacy

A checkpoint carries only its listed parts, never transcript text.

## NFR-008 — accessibility

Every report reads correctly as plain text, top to bottom.

## NFR-009 — observability

Every overwrite, conflict and duplicate shows in the run that caused it.

## NFR-010 — accuracy

Evidence and approvals are marked current or stale correctly.

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### Requirements in detail

#### NFR-001

**Statement:** The resuming worker sees the full pre-action view without waiting on the product.

**Category:** performance

**Metric:** Time from opening a ticket to seeing the pre-action view, excluding the smoke check's own run time

**Target:** p95 at most 5 seconds for a work log of 1,000 items

**Source:** The work log held 449 closed-item lines and 2 open items on 2026-12-12; 1,000 items is about twice that. Q-014, measured 2026-12-12: 187 handoff-marker comments in the 4 weeks ending 2026-12-12 (America/Chicago), 46.75 per week. The busiest day, 2026-11-25, named 11 distinct actors. Concurrent workers at one moment were not measured.

**Measurement:** Time 100 openings of fixture tickets on a log of 1,000 items, offline, and take the 95th percentile.

**Priority:** should

**Applies to:** FR-002, FR-007, FR-009, FR-010

#### NFR-002

**Statement:** Merging and conflict detection hold for a busy board.

**Category:** scale

**Metric:** Branches merged at once with every conflict surfaced

**Target:** 20 branches touching the same 10 items, 0 conflicts missed

**Source:** Q-014, measured 2026-12-12: the busiest day of handoff-marker comments, 2026-11-25 America/Chicago, named 11 distinct actors across 53 comments. Concurrent branches at one moment were not measured. Issue 430's invariant is 4 subtasks. The target of 20 branches is a design ceiling above that day's 11 named actors, not a measured concurrency.

**Measurement:** Run the parallel-merge fixture with 20 branches and compare conflicts shown with the fixture's answer key.

**Priority:** should

**Applies to:** FR-014, FR-015

#### NFR-003

**Statement:** A worker can resume without the network, from what the last sync brought back, and sees when that was.

**Category:** availability

**Metric:** Share of cold-start fixture runs completed with no network

**Target:** 100% of 40 runs

**Source:** Issue 430 comment 7624861457: the fixture runs with no transcript and no network. The pilot is release 1 on the planning board, from the indicative exit 2027-03-31 through 2027-04-30. 40 runs is NFR-010's 4 variants times 10. Q-008's share is still unmeasured.

**Measurement:** Run all 40 cold-start runs (SC-001 to SC-004, 10 each) with the network disabled during the release 1 pilot, 2027-03-31 through 2027-04-30.

**Priority:** must

**Applies to:** FR-007, FR-008, FR-009

#### NFR-004

**Statement:** Compaction never removes what a ticket still needs, including its earlier checkpoints.

**Category:** retention

**Metric:** Checkpoints (current and earlier), open conflicts, unresolved blockers, unsynced changes and referenced prerequisites lost across nightly compactions

**Target:** 0 lost across 30 consecutive nightly compactions

**Source:** Issue 430: never prune open work, unresolved handoffs or conflicts, referenced prerequisites that cannot be recovered, or unsynced events. 30 nights is one month of nightly runs, about twice the 14-day window Q-004 proposes.

**Measurement:** Run 30 compactions on the fixture log and compare each open item's checkpoint, conflicts and prerequisites before and after.

**Priority:** must

**Applies to:** FR-007, FR-017

#### NFR-005

**Statement:** A closed ticket's last checkpoint remains recoverable.

**Category:** durability

**Metric:** Closed tickets whose last checkpoint cannot be found

**Target:** 0 found missing on day 7 after closing, inside the 14-day window Q-004 proposes (provisional), and 0 on day 30, from the archive

**Source:** Issue 430 retention direction; the 14-day window is Q-004's first option and is provisional until Q-004 is decided.

**Measurement:** For 20 tickets closed in the pilot, look up the last checkpoint on day 7 after closing, and again on day 30 from the archive.

**Priority:** must

**Applies to:** FR-011

#### NFR-006

**Statement:** A checkpoint never carries a secret.

**Category:** security

**Metric:** Secret values found in checkpoints and Resume here sections

**Target:** 0 in the pilot

**Source:** Ticket bodies are readable by everyone with tracker access.

**Measurement:** Scan every checkpoint written in the pilot for credential and token patterns, and review a sample of 20 by hand.

**Priority:** must

**Applies to:** FR-001, FR-003

#### NFR-007

**Statement:** A checkpoint carries only its listed parts, never transcript text.

**Category:** privacy

**Metric:** Checkpoints containing text beyond the listed parts

**Target:** 0 in the pilot

**Source:** Issue 430: humans steer without reading an agent transcript; transcripts may hold private context.

**Measurement:** Review every checkpoint in the pilot against the parts FR-001 lists.

**Priority:** must

**Applies to:** FR-001

#### NFR-008

**Statement:** Every report reads correctly as plain text, top to bottom.

**Category:** accessibility

**Metric:** Pieces of information conveyed only by color, position, layout or order across the 9 reports

**Target:** 0, per WCAG 2.2 success criteria 1.3.1 Info and Relationships, 1.3.2 Meaningful Sequence, 1.3.3 Sensory Characteristics and 1.4.1 Use of Color, applied to plain-text reports through WCAG2ICT

**Source:** WCAG 2.2, W3C Recommendation, current version 12 December 2024 (first published 5 October 2023), and the W3C note WCAG2ICT for non-web content.

**Measurement:** Read each of the reports WF-001 to WF-009 aloud with a screen reader and list anything lost.

**Priority:** must

#### NFR-009

**Statement:** Every overwrite, conflict and duplicate shows in the run that caused it.

**Category:** observability

**Metric:** Overwrites, conflicts and duplicates missing from their run's report, across the fixtures

**Target:** 0

**Source:** Problems P-002 to P-004.

**Measurement:** Run the round-trip suite (20 runs), the parallel-merge suite (24 orders) and the race fixture (50 runs), and compare each run's report with its answer key.

**Priority:** must

**Applies to:** FR-004, FR-005, FR-006, FR-015, FR-018, FR-026

#### NFR-010

**Statement:** Evidence and approvals are marked current or stale correctly.

**Category:** accuracy

**Metric:** Wrong current or stale markings across the cold-start fixtures

**Target:** 0 in 40 runs

**Source:** Problem P-005; 40 runs is the 4 variants of O-001's fixture times 10.

**Measurement:** Run the 4 cold-start variants (SC-001 to SC-004) 10 times each and score every current or stale marking against the answer key.

**Priority:** must

**Applies to:** FR-002, FR-010, FR-019

### Not applicable in detail

#### localisation

**Reason:** The board and its trackers work in English only; revisit if a client board needs another language.

<!-- /prd-forge:details -->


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


---

# Assumptions, risks and dependencies

Three dependencies are the upstream fixes, treated as landing. The highest risk is a checkpoint that goes stale unnoticed (R-001).

## Assumptions

| ID | Assumption | If false |
| --- | --- | --- |
| A-001 | A resuming worker reads the ticket's checkpoint before acting. | O-001 cannot be met; FR-007 would have to be enforced at session start, and section 10 would need a rule for it. |
| A-002 | The trackers Rick uses let people edit a section of a ticket's text and let it be read back. | FR-005 holds for GitHub Issues only; OUT-004 stays out of scope. |
| A-003 | Every ticket in progress can name a smoke check that a fresh worker can re-run offline. | FR-008 becomes 'record that no smoke check exists', and O-001's target applies only to tickets that have one. |
| A-004 | The three upstream fixes, wiki_ticket_sdd PRs 456, 457 and 458, stay in place under release 1 work; all three merged on 2026-12-12. | Releases 1 and 2 must carry the parent close guard, the archive fold and archived-prerequisite resolution itself; FR-017 and FR-020 grow. |
| A-005 | A checkpoint short enough to read at a glance, at most 15 lines, carries enough to resume. | The checkpoint grows into a second log, against the non-goals; section 6 must be revisited. |

## Risks

| ID | Risk | L | I | By |
| --- | --- | --- | --- | --- |
| R-001 | Workers stop updating the checkpoint and it goes stale without anyone noticing. | high | high | 2027-02-28 |
| R-002 | Conflict and overwrite reports become so frequent that people stop reading them. | medium | medium | 2027-03-15 |
| R-003 | The tracker's search lag keeps producing duplicate tickets. | medium | high | 2027-03-15 |
| R-004 | The fork drifts from upstream Wiki Ticket SDD and loses its fixes. | medium | medium | 2027-01-15 |
| R-005 | Workers read the checkpoint as an approval or a claim. | medium | high | 2027-02-28 |

## Dependencies

| ID | Need | From | Status | By |
| --- | --- | --- | --- | --- |
| D-001 | Closing a parent is refused while any child is open. | Wiki Ticket SDD maintainers, PR 456 (worklog close guard) | delivered | 2026-12-12 |
| D-002 | Nightly compaction runs green and folds the archive, so retention can be measured. | Wiki Ticket SDD maintainers, PR 457 (compaction fix) | delivered | 2026-12-12 |
| D-003 | The roadmap resolves prerequisites that moved to the archive. | Wiki Ticket SDD maintainers, PR 458 (archived prerequisites) | delivered | 2026-12-12 |
| D-004 | The board's supported claim process, which the product links to and does not run (OUT-002). | Planning board maintainers | requested | 2027-02-15 |
| D-005 | An offline test tracker that can simulate edits, search lag and concurrent sync runs. | Wiki Ticket SDD maintainers (the existing fake tracker, to be extended) | requested | 2027-02-01 |

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### Assumptions in detail

#### A-001

**Assumption:** A resuming worker reads the ticket's checkpoint before acting.

**If false:** O-001 cannot be met; FR-007 would have to be enforced at session start, and section 10 would need a rule for it.

**Validated by:** The cold-start fixture: record whether each run reads the checkpoint first.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Category:** usability

**Evidence:** some

**Validate by:** 2027-02-28

#### A-002

**Assumption:** The trackers Rick uses let people edit a section of a ticket's text and let it be read back.

**If false:** FR-005 holds for GitHub Issues only; OUT-004 stays out of scope.

**Validated by:** Q-011's spike on Jira, Azure DevOps and Linear.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Category:** feasibility

**Evidence:** some

**Validate by:** 2027-01-31

#### A-003

**Assumption:** Every ticket in progress can name a smoke check that a fresh worker can re-run offline.

**If false:** FR-008 becomes 'record that no smoke check exists', and O-001's target applies only to tickets that have one.

**Validated by:** Count tickets in the pilot that name a runnable smoke check.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Category:** feasibility

**Evidence:** none

**Validate by:** 2027-02-28

#### A-004

**Assumption:** The three upstream fixes, wiki_ticket_sdd PRs 456, 457 and 458, stay in place under release 1 work; all three merged on 2026-12-12.

**If false:** Releases 1 and 2 must carry the parent close guard, the archive fold and archived-prerequisite resolution itself; FR-017 and FR-020 grow.

**Validated by:** The PRs' merge state: all three merged on 2026-12-12; re-check that their tests still pass when release 1 work starts.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Category:** viability

**Evidence:** strong

**Validate by:** 2027-01-15

#### A-005

**Assumption:** A checkpoint short enough to read at a glance, at most 15 lines, carries enough to resume.

**If false:** The checkpoint grows into a second log, against the non-goals; section 6 must be revisited.

**Validated by:** The cold-start fixture's scores against checkpoint length.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Category:** usability

**Evidence:** none

**Validate by:** 2027-02-28

### Risks in detail

#### R-001

**Risk:** Workers stop updating the checkpoint and it goes stale without anyone noticing.

**Likelihood:** high

**Impact:** high

**Mitigation:** FR-002 and FR-010 mark stale evidence and approvals automatically. FR-032 is the session-end check: when a session ends, every ticket still in progress that the session changed must show a checkpoint recorded in that session, or the ticket shows 'no checkpoint' and the coordinator is told.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Trigger:** More than 1 in 10 tickets in progress has a stale checkpoint at the daily review.

**Response:** reduce

**Mitigation by:** 2027-02-28

**Status:** open

#### R-002

**Risk:** Conflict and overwrite reports become so frequent that people stop reading them.

**Likelihood:** medium

**Impact:** medium

**Mitigation:** Reports list only real disagreements (equal values raise no conflict, FR-015) and say 'no fields replaced' when nothing changed (FR-006).

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Trigger:** More than 5 conflicts per day on the board.

**Response:** reduce

**Mitigation by:** 2027-03-15

**Status:** open

#### R-003

**Risk:** The tracker's search lag keeps producing duplicate tickets.

**Likelihood:** medium

**Impact:** high

**Mitigation:** FR-018 reports every duplicate in the same run, and the existing collapse repairs it; a guarantee is a non-goal.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Trigger:** Any unreported duplicate in the race fixture.

**Response:** reduce

**Mitigation by:** 2027-03-15

**Status:** open

#### R-004

**Risk:** The fork drifts from upstream Wiki Ticket SDD and loses its fixes.

**Likelihood:** medium

**Impact:** medium

**Mitigation:** Q-002 decides fork or upstream before release 1; most changes here also fix upstream bugs.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Trigger:** An upstream fix that does not reach the fork within one release.

**Response:** avoid

**Mitigation by:** 2027-01-15

**Status:** open

#### R-005

**Risk:** Workers read the checkpoint as an approval or a claim.

**Likelihood:** medium

**Impact:** high

**Mitigation:** FR-009 and FR-010 show claims, verdicts and approvals with their own records; TR-005 and TR-006 keep them out of the checkpoint's authority.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Trigger:** Any fixture run that treats a checkpoint as permission.

**Response:** reduce

**Mitigation by:** 2027-02-28

**Status:** open

### Dependencies in detail

#### D-001

**Need:** Closing a parent is refused while any child is open.

**From:** Wiki Ticket SDD maintainers, PR 456 (worklog close guard)

**Status:** delivered

**By:** 2026-12-12

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Blocks:** ST-012

#### D-002

**Need:** Nightly compaction runs green and folds the archive, so retention can be measured.

**From:** Wiki Ticket SDD maintainers, PR 457 (compaction fix)

**Status:** delivered

**By:** 2026-12-12

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Blocks:** ST-004, ST-009

#### D-003

**Need:** The roadmap resolves prerequisites that moved to the archive.

**From:** Wiki Ticket SDD maintainers, PR 458 (archived prerequisites)

**Status:** delivered

**By:** 2026-12-12

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Blocks:** ST-005

#### D-004

**Need:** The board's supported claim process, which the product links to and does not run (OUT-002).

**From:** Planning board maintainers

**Status:** requested

**By:** 2027-02-15

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Blocks:** ST-005

#### D-005

**Need:** An offline test tracker that can simulate edits, search lag and concurrent sync runs.

**From:** Wiki Ticket SDD maintainers (the existing fake tracker, to be extended)

**Status:** requested

**By:** 2027-02-01

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Blocks:** ST-002, ST-010

<!-- /prd-forge:details -->


---

# Open questions

17 questions. Each is Rick's to decide; Q-001 asks him to confirm that, and who approves the set.

| ID | Question | Decider | By |
| --- | --- | --- | --- |
| Q-001 | Who approves this PRD, and is the sponsor the decider for every other open question and the owner of each objective, risk and assumption? | Richard Hightower, sponsor | 2027-01-08 |
| Q-002 | Is Harness Handoff a fork of Wiki Ticket SDD, or are these changes made upstream in Wiki Ticket SDD itself? | Richard Hightower, sponsor | 2027-01-15 |
| Q-003 | Who owns the ticket text in the tracker: does the product read the Resume here section back and check it for conflicts (recommended), or stay push-only and refuse tracker edits? | Richard Hightower, sponsor | 2027-01-15 |
| Q-004 | How long do closed items' checkpoints stay in the local log: a rolling window of 14 days, until the next release, or both; and what is kept when no tracker is configured? | Richard Hightower, sponsor | 2027-01-31 |
| Q-005 | Must a close cite evidence for the revision closed whenever the item has acceptance criteria? | Richard Hightower, sponsor | 2027-01-15 |
| Q-006 | Is the wiki annotation loop (FR-022 to FR-025) in release 3, or later? | Richard Hightower, sponsor | 2027-03-31 |
| Q-007 | Confirm OUT-002: the product reports a claim mismatch and links the board's claim process, and the sponsor reconciles it (TR-006). Or is reconciling in scope? | Richard Hightower, sponsor | 2027-01-15 |
| Q-008 | What share of cold-start runs reach the correct next action today, from the current ticket snapshot with no checkpoint? | Richard Hightower, sponsor | 2027-02-15 |
| Q-009 | How many duplicate tickets does the two-syncer race produce today in 50 runs, and how many are reported? | Richard Hightower, sponsor | 2027-02-15 |
| Q-010 | What share of the last 50 closures across the board and wiki_ticket_sdd cite evidence for the revision closed? | Richard Hightower, sponsor | 2027-02-15 |
| Q-011 | Can Jira, Azure DevOps and Linear each round-trip one section of a ticket's text without losing people's edits? | Richard Hightower, sponsor | 2027-01-31 |
| Q-012 | How satisfied is each persona at each stage of J-001, J-002 and J-003 today, on a 1 to 5 scale? | Richard Hightower, sponsor | 2027-01-31 |
| Q-013 | How many wiki annotations are lost on a republish today? | Richard Hightower, sponsor | 2027-04-30 |
| Q-014 | How often does a ticket change hands, per week, on the board? | Richard Hightower, sponsor | 2027-01-31 |
| Q-015 | Which teams beyond the planning board would use Harness Handoff, and how many? | Richard Hightower, sponsor | 2027-03-31 |
| Q-016 | Release 1 is the golden thread only, so same-field conflicts in parallel work, late changes, duplicate reporting and the parent close (FR-013 to FR-020 and FR-028) wait for release 2. Must any of them move into release 1? | Richard Hightower, sponsor | 2027-01-31 |
| Q-017 | How stale may the claim, the pending gates and the current revision be when a worker resumes offline: as of the last sync, or no older than a set number of hours? | Richard Hightower, sponsor | 2027-01-31 |

## Q-001

Who approves this PRD, and is the sponsor the decider for every other open question and the owner of each objective, risk and assumption?

## Q-002

Is Harness Handoff a fork of Wiki Ticket SDD, or are these changes made upstream in Wiki Ticket SDD itself?

## Q-003

Who owns the ticket text in the tracker: does the product read the Resume here section back and check it for conflicts (recommended), or stay push-only and refuse tracker edits?

## Q-004

How long do closed items' checkpoints stay in the local log: a rolling window of 14 days, until the next release, or both; and what is kept when no tracker is configured?

## Q-005

Must a close cite evidence for the revision closed whenever the item has acceptance criteria?

## Q-006

Is the wiki annotation loop (FR-022 to FR-025) in release 3, or later?

## Q-007

Confirm OUT-002: the product reports a claim mismatch and links the board's claim process, and the sponsor reconciles it (TR-006). Or is reconciling in scope?

## Q-008

What share of cold-start runs reach the correct next action today, from the current ticket snapshot with no checkpoint?

## Q-009

How many duplicate tickets does the two-syncer race produce today in 50 runs, and how many are reported?

## Q-010

What share of the last 50 closures across the board and wiki_ticket_sdd cite evidence for the revision closed?

## Q-011

Can Jira, Azure DevOps and Linear each round-trip one section of a ticket's text without losing people's edits?

## Q-012

How satisfied is each persona at each stage of J-001, J-002 and J-003 today, on a 1 to 5 scale?

## Q-013

How many wiki annotations are lost on a republish today?

## Q-014

How often does a ticket change hands, per week, on the board?

## Q-015

Which teams beyond the planning board would use Harness Handoff, and how many?

## Q-016

Release 1 is the golden thread only, so same-field conflicts in parallel work, late changes, duplicate reporting and the parent close (FR-013 to FR-020 and FR-028) wait for release 2. Must any of them move into release 1?

## Q-017

How stale may the claim, the pending gates and the current revision be when a worker resumes offline: as of the last sync, or no older than a set number of hours?

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### Q-001

**Question:** Who approves this PRD, and is the sponsor the decider for every other open question and the owner of each objective, risk and assumption?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-08

**Blocks:** O-001, O-002, O-003, O-004, O-005

**Spike:** Options: the sponsor approves and owns every objective, or a named second person approves while the sponsor still decides the other questions. Not chosen.

### Q-002

**Question:** Is Harness Handoff a fork of Wiki Ticket SDD, or are these changes made upstream in Wiki Ticket SDD itself?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-15

**Blocks:** FR-015, FR-017, FR-020

**Spike:** List which requirements are also upstream bug fixes; time-boxed to 2 days.

### Q-003

**Question:** Who owns the ticket text in the tracker: does the product read the Resume here section back and check it for conflicts (recommended), or stay push-only and refuse tracker edits?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-15

**Blocks:** FR-004, FR-005

**Spike:** Round-trip 20 edits through the test tracker under each option; time-boxed to 3 days.

### Q-004

**Question:** How long do closed items' checkpoints stay in the local log: a rolling window of 14 days, until the next release, or both; and what is kept when no tracker is configured?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-31

**Blocks:** NFR-005

**Spike:** Measure log size and lookups under each option on the current log; time-boxed to 2 days.

### Q-005

**Question:** Must a close cite evidence for the revision closed whenever the item has acceptance criteria?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-15

**Blocks:** FR-020

**Spike:** Options: a close of an item with acceptance criteria must cite the revision, or a close may say only that the work is done. Not chosen.

### Q-006

**Question:** Is the wiki annotation loop (FR-022 to FR-025) in release 3, or later?

**Decider:** Richard Hightower, sponsor

**By:** 2027-03-31

**Blocks:** FR-022, FR-023, FR-024, FR-025

**Spike:** Options: the annotation loop ships in release 3, or it waits for a later release. Not chosen.

### Q-007

**Question:** Confirm OUT-002: the product reports a claim mismatch and links the board's claim process, and the sponsor reconciles it (TR-006). Or is reconciling in scope?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-15

**Blocks:** FR-009

**Spike:** Options: the product only reports the mismatch and links the board's claim process, or the product reconciles the claim itself. Not chosen.

### Q-008

**Question:** What share of cold-start runs reach the correct next action today, from the current ticket snapshot with no checkpoint?

**Decider:** Richard Hightower, sponsor

**By:** 2027-02-15

**Blocks:** O-001

**Spike:** Four variants, SC-001 to SC-004, 10 runs each. Unmeasured on 2026-12-12: no runnable Book Harness fixture in wiki_ticket_sdd, so the share was not scored.

### Q-009

**Question:** How many duplicate tickets does the two-syncer race produce today in 50 runs, and how many are reported?

**Decider:** Richard Hightower, sponsor

**By:** 2027-02-15

**Blocks:** O-003

**Spike:** Measured 2026-12-12: 50 of 50 runs created 1 extra ticket; 0 of 50 reports named both keys. Method and lines are in section 3. The fake adapter's lag was imposed, not shipped.

### Q-010

**Question:** What share of the last 50 closures across the board and wiki_ticket_sdd cite evidence for the revision closed?

**Decider:** Richard Hightower, sponsor

**By:** 2027-02-15

**Blocks:** O-004

**Spike:** Measured 2026-12-12: 9 of 50 newest planning-board closes cite a commit-shaped SHA, a pull URL, or the word revision. Rubric is in section 3. wiki_ticket_sdd is outside that window.

### Q-011

**Question:** Can Jira, Azure DevOps and Linear each round-trip one section of a ticket's text without losing people's edits?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-31

**Blocks:** FR-005

**Spike:** Unmeasured on 2026-12-12. wiki_ticket_sdd has GitHub and fake adapters only. No Jira, Azure DevOps or Linear sandbox round trip was run.

### Q-012

**Question:** How satisfied is each persona at each stage of J-001, J-002 and J-003 today, on a 1 to 5 scale?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-31

**Blocks:** ST-001, ST-004, ST-005

**Spike:** Options: the sponsor scores each stage 1 to 5 from today's board, or scores them after a pilot session. Not chosen. J-004 and ST-018 wait on the same scores.

### Q-013

**Question:** How many wiki annotations are lost on a republish today?

**Decider:** Richard Hightower, sponsor

**By:** 2027-04-30

**Blocks:** O-005

**Spike:** Loss on republish is unmeasured: no republish was run. The last three design-freeze pages had 0 reader annotations on 2026-12-12. That is not a count of notes lost.

### Q-014

**Question:** How often does a ticket change hands, per week, on the board?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-31

**Blocks:** NFR-001

**Spike:** Measured 2026-12-12: 187 marker comments (`<!-- handoff` or `<!-- review-handoff`) from 2026-11-14 through 2026-12-12 America/Chicago, 46.75 per week. Busiest day 2026-11-25 named 11 distinct actors. Concurrency at one moment was not measured.

### Q-015

**Question:** Which teams beyond the planning board would use Harness Handoff, and how many?

**Decider:** Richard Hightower, sponsor

**By:** 2027-03-31

**Blocks:** O-005

**Spike:** Options: the sponsor names the teams and a count, or the market stays the planning board only. Not chosen. No teams were inferred.

### Q-016

**Question:** Release 1 is the golden thread only, so same-field conflicts in parallel work, late changes, duplicate reporting and the parent close (FR-013 to FR-020 and FR-028) wait for release 2. Must any of them move into release 1?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-31

**Blocks:** REL-001, FR-014, FR-015, FR-018

**Spike:** Options: leave FR-014, FR-015 and FR-018 in release 2, or move any of them into release 1. Not chosen.

### Q-017

**Question:** How stale may the claim, the pending gates and the current revision be when a worker resumes offline: as of the last sync, or no older than a set number of hours?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-31

**Blocks:** FR-009, NFR-003

**Spike:** Options: a copy from the last sync is fresh at any age if its time is shown, or a copy older than a limit the sponsor sets is not fresh enough and the next action stays not permitted. Not chosen. The product does not pick the limit.

<!-- /prd-forge:details -->


---

# Release plan

Three releases. Release 1 is exactly the golden thread. Dates are indicative.

## REL-001 — Safe handoff

First because it is the golden thread: every later feature depends on a ticket that survives a handoff.

Target 2027-03-31 (indicative).

## REL-002 — Safe parallel updates

Second because parallel work reuses release 1's checkpoint and conflict report; Q-016 may pull parts forward.

Target 2027-06-30 (indicative).

## REL-003 — Sponsor steering

Third because it reads the history and checkpoints releases 1 and 2 make trustworthy.

Target 2027-09-30 (indicative).

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### REL-001

**Name:** Safe handoff

**Outcomes:**

- A resuming worker, with no transcript, sees whether the next action is permitted and either takes it or stops at a named blocker
- The sponsor sees a tracker edit to the Resume here section kept, or shown as a conflict, and never replaced silently
- A holding worker sees every tracker field that run replaced, in the sync report
- A reviewer sees each verdict and approval tied to the revision it covered, never a later one
- When a session ends, the coordinator sees which in-progress tickets that session changed have no checkpoint

**Journey stages:** ST-001, ST-002, ST-003, ST-004, ST-005, ST-006

**Requirements:** FR-001, FR-002, FR-003, FR-004, FR-005, FR-006, FR-007, FR-008, FR-009, FR-010, FR-011, FR-012, FR-026, FR-027, FR-029, FR-030, FR-032

**Objectives:** O-001, O-002, O-004

**Depends on:** D-001, D-002, D-003, D-004, D-005

**Exit criteria:**

1. Cold-start fixture: at least 9 of 10 runs correct per variant, 0 gates passed, 0 completed work redone
2. Round-trip fixture: 0 lost edits in 20 of 20 runs

**Target date:** 2027-03-31

**Date status:** indicative

**Rationale:** First because it is the golden thread: every later feature depends on a ticket that survives a handoff.

### REL-002

**Name:** Safe parallel updates

**Outcomes:**

- Parallel work never loses an edit silently
- No duplicate tracker ticket goes unreported
- A parent closes only on current evidence for each subtask

**Journey stages:** ST-007, ST-008, ST-009, ST-010, ST-011, ST-012

**Requirements:** FR-013, FR-014, FR-015, FR-016, FR-017, FR-018, FR-019, FR-020, FR-028, FR-031

**Objectives:** O-002, O-003, O-004

**Depends on:** D-001, D-002, D-003

**Exit criteria:**

1. Parallel-merge fixture: 0 lost edits in all 24 orders
2. Race fixture: 0 unreported duplicates in 50 runs
3. Pilot audit: 100% of closures cite current evidence

**Target date:** 2027-06-30

**Date status:** indicative

**Rationale:** Second because parallel work reuses release 1's checkpoint and conflict report; Q-016 may pull parts forward.

### REL-003

**Name:** Sponsor steering

**Outcomes:**

- The sponsor catches up on two weeks of work without reading a transcript
- Every wiki annotation is answered and none is lost on a republish

**Journey stages:** ST-013, ST-014, ST-015, ST-016, ST-017, ST-018

**Requirements:** FR-021, FR-022, FR-023, FR-024, FR-025

**Objectives:** O-005

**Exit criteria:**

1. 0 unresolved annotations lost across at least 3 republishes

**Target date:** 2027-09-30

**Date status:** indicative

**Rationale:** Third because it reads the history and checkpoints releases 1 and 2 make trustworthy.

<!-- /prd-forge:details -->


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
| pilot | Release 1 used on the planning board, measured by the fixtures. |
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

**Meaning:** Release 1 used on the planning board, measured by the fixtures.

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


---

# Change log and approvals

## 0.4.0 — 2026-12-12

Recorded the 2026-12-12 spike results for Q-008 through Q-015 in section 3 and in the NFR sources. Q-008, Q-011, Q-013's loss count and Q-015 stay unmeasured. Settled checkpoint history under compaction (FR-007, C-004), named the session-end check (FR-032), and left Q-017's freshness limit unchosen. Split requirements and J-003, and added the blocked Resume here state. Which checkpoint parts are required, the approver, satisfaction scores, named teams, and whether FR-014, FR-015 and FR-018 move into release 1 still wait on Rick.

No approval is recorded: the approver is open question Q-001.

## 0.3.0 — 2026-12-12

Cleared the remaining blocking defects: J-002 stages and FR-015 no longer assume branches; FR-005 and FR-007 no longer name storage or compaction; FR-011 and FR-012 agree that only the claim holder records a next action and any worker may record a blocker. A sync now brings back the claim, gates and newest revision, shown with their time (FR-009, NFR-003); how stale they may be is Q-017. Added handoffs and both-outcome acceptance to journey stages, and glossary entries for terms used in acceptance criteria. FR-001 now names the checkpoint instead of listing its fields; FR-014's outcome is what the coordinator is told after combining.

## 0.2.0 — 2026-12-12

Fixed every blocking defect the adversary found in sections 7, 8 and 10 and the engineer review's four cannot-build gaps: FR-026 resolves a Resume here conflict in release 1; FR-027 checks prerequisites; 'next permitted action' has one definition; verdicts are separated from the sponsor's approvals; never-delegated decisions now belong to the sponsor; FR-017 rewritten without storage terms; the parent close split into FR-020 and FR-028; WF-008 and WF-009 added for empty and red states. Vocabulary now matches Wiki Ticket SDD: compaction, not trim; sync, not publish, for the tracker. PRs 456, 457 and 458 merged on 2026-12-12, so D-001 to D-003 are delivered.

## 0.1.0 — 2026-12-12

Whole set drafted from issue 430, its eight comments, the handoff ticket audit and the earlier plan. Rick's decisions are open questions Q-001 to Q-016; no approver is named yet. Release 1 is the golden thread (handoff and resume); release 2 is parallel safety; release 3 is sponsor steering. The three upstream fixes (wiki_ticket_sdd PRs 456, 457, 458) are treated as landing (D-001 to D-003). The one-way body publish is handled in release 1; same-field last-write-wins and the non-atomic create in release 2.

No approval is recorded: the approver is open question Q-001.

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### 0.1.0

**Summary:** Whole set drafted from issue 430, its eight comments, the handoff ticket audit and the earlier plan. Rick's decisions are open questions Q-001 to Q-016; no approver is named yet. Release 1 is the golden thread (handoff and resume); release 2 is parallel safety; release 3 is sponsor steering. The three upstream fixes (wiki_ticket_sdd PRs 456, 457, 458) are treated as landing (D-001 to D-003). The one-way body publish is handled in release 1; same-field last-write-wins and the non-atomic create in release 2.

**Date:** 2026-12-12

**Title:** First draft from planning-board issue 430

**Author:** Draft author: Grok Build worker bc-14323d3c, following prd-forge 0.14.0 by hand

**Sections:** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15

### 0.2.0

**Summary:** Fixed every blocking defect the adversary found in sections 7, 8 and 10 and the engineer review's four cannot-build gaps: FR-026 resolves a Resume here conflict in release 1; FR-027 checks prerequisites; 'next permitted action' has one definition; verdicts are separated from the sponsor's approvals; never-delegated decisions now belong to the sponsor; FR-017 rewritten without storage terms; the parent close split into FR-020 and FR-028; WF-008 and WF-009 added for empty and red states. Vocabulary now matches Wiki Ticket SDD: compaction, not trim; sync, not publish, for the tracker. PRs 456, 457 and 458 merged on 2026-12-12, so D-001 to D-003 are delivered.

**Date:** 2026-12-12

**Title:** Fixes from the first grading round

**Author:** Draft author: Grok Build worker bc-14323d3c, following prd-forge 0.14.0 by hand

**Sections:** 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15

### 0.3.0

**Summary:** Cleared the remaining blocking defects: J-002 stages and FR-015 no longer assume branches; FR-005 and FR-007 no longer name storage or compaction; FR-011 and FR-012 agree that only the claim holder records a next action and any worker may record a blocker. A sync now brings back the claim, gates and newest revision, shown with their time (FR-009, NFR-003); how stale they may be is Q-017. Added handoffs and both-outcome acceptance to journey stages, and glossary entries for terms used in acceptance criteria. FR-001 now names the checkpoint instead of listing its fields; FR-014's outcome is what the coordinator is told after combining.

**Date:** 2026-12-12

**Title:** Fixes from the second grading round

**Author:** Draft author: Grok Build worker bc-14323d3c, following prd-forge 0.14.0 by hand

**Sections:** 4, 5, 7, 8, 10, 12, 14, 15

### 0.4.0

**Summary:** Recorded the 2026-12-12 spike results for Q-008 through Q-015 in section 3 and in the NFR sources. Q-008, Q-011, Q-013's loss count and Q-015 stay unmeasured. Settled checkpoint history under compaction (FR-007, C-004), named the session-end check (FR-032), and left Q-017's freshness limit unchosen. Split requirements and J-003, and added the blocked Resume here state. Which checkpoint parts are required, the approver, satisfaction scores, named teams, and whether FR-014, FR-015 and FR-018 move into release 1 still wait on Rick.

**Date:** 2026-12-12

**Title:** Baselines, engineer gaps, and the third grading pass

**Author:** Draft author: Grok Build worker bc-c5fa3f50, following prd-forge 0.14.0

**Sections:** 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15

<!-- /prd-forge:details -->
