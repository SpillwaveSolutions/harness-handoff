---
id: harness-handoff-objectives-metrics
kind: objectives-metrics
schema: prd-forge/objectives-metrics@1
title: Business objectives and success metrics
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 3
order: 30
score: 88
blocking: 0
graded: 2026-12-12
objectives:
  - id: O-001
    objective: A fresh worker reaches the correct next action from the ticket alone.
    problems: [P-001]
    metric: >-
      Share of cold-start fixture runs in which the resuming worker's first action is the correct next permitted action or the correct stop, judged against the fixture's answer key
    measurement: >-
      Run each cold-start fixture variant 10 times from one compacted, tracker-round-tripped ticket with pinned artifacts, no transcript and no network; a reviewer who did not write the fixture scores each run.
    indicator: leading
    baseline: >-
      Unmeasured on 2026-12-12. wiki_ticket_sdd at 3898aa81 has no runnable Book Harness cold-start fixture, so the share of correct first actions was not scored. See Q-008.
    baseline_question: Q-008
    target: >-
      At least 9 of 10 runs, 90%, per variant, and 0 runs that pass a gate or redo completed work.
    by: 2027-03-31
    owner: Richard Hightower, sponsor (proposed; Q-001)
  - id: O-002
    objective: No edit made by a worker or a person is lost without a visible conflict.
    problems: [P-002, P-003]
    metric: >-
      Count of edits lost without a surfaced conflict across the parallel-merge suite (all 24 merge orders of four subtasks) and 20 runs of the tracker round-trip suite
    measurement: >-
      Run both suites offline against the test tracker on every change to merging or syncing; count edits that appear in neither the final value nor a conflict.
    indicator: lagging
    baseline: >-
      24 of 24 merge orders lose one of two title edits silently (issue 430 audit, 2026-12-11); every tracker-side body edit is replaced at the next sync (code reading, 2026-12-12).
    target: 0 lost edits in all 24 orders and in 20 of 20 round-trip runs.
    by: 2027-06-30
    owner: Richard Hightower, sponsor (proposed; Q-001)
  - id: O-003
    objective: No duplicate tracker ticket goes unreported.
    problems: [P-004]
    metric: >-
      Duplicates created, and duplicates not named in the same run's report, across 50 runs of the two-syncer race fixture
    measurement: >-
      Run two sync runs against the test tracker with a search delay of 5 seconds, 50 times; compare tickets created with the run reports.
    indicator: lagging
    baseline: >-
      Measured 2026-12-12 on wiki_ticket_sdd 3898aa81: 50 of 50 two-syncer runs created 2 tickets for 1 item (1 extra), and 0 of 50 reports named both keys. The shipped fake adapter has no search lag, so the runs imposed a 5-second pull-visibility lag. This was not a race against GitHub. See Q-009.
    baseline_question: Q-009
    target: 0 unreported duplicates in 50 runs.
    by: 2027-06-30
    owner: Richard Hightower, sponsor (proposed; Q-001)
  - id: O-004
    objective: >-
      Every completion and approval is backed by evidence for the revision it covers.
    problems: [P-005]
    metric: >-
      Share of closed items with acceptance criteria whose close cites evidence for the revision closed, and count of approvals shown against a revision they did not cover
    measurement: >-
      Audit every close and approval in the release 1 and release 2 pilots, 20 closures or more, against the revision each names.
    indicator: lagging
    baseline: >-
      Measured 2026-12-12: 9 of the 50 newest closed non-PR issues cite a commit-shaped SHA, a pull URL, or the word revision in the closing comment. All 50 are planning-board issues closed 2026-12-09 through 2026-12-11; wiki_ticket_sdd contributes 0 of that combined window. See Q-010.
    baseline_question: Q-010
    target: >-
      100% of pilot closures cite current evidence, and 0 approvals shown against a changed revision.
    by: 2027-06-30
    owner: Richard Hightower, sponsor (proposed; Q-001)
  - id: O-005
    objective: >-
      The sponsor steers from the tracker and the wiki without reading a transcript, and no feedback is lost on a republish.
    problems: [P-006]
    metric: >-
      Unresolved wiki annotations missing after a republish, across the release 3 pilot
    measurement: >-
      Before each republish in the pilot, list unresolved annotations; after it, check each is still visible or resolved.
    indicator: lagging
    baseline: >-
      Loss on republish is unmeasured: no republish was run. On 2026-12-12 the wiki clone's last three design-freeze pages (v0.24.10, v0.24.11, v0.24.12) had 0 reader annotations. See Q-013.
    baseline_question: Q-013
    target: 0 unresolved annotations lost across at least 3 republishes.
    by: 2027-09-30
    owner: Richard Hightower, sponsor (proposed; Q-001)
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-customer-market, kind: customer-market, path: ./02-customer-market.md, title: "Target customer and market" }
  next: { id: harness-handoff-personas, kind: personas, path: ./04-personas.md, title: "Users and personas" }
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
