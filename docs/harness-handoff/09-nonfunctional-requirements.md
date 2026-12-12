---
id: harness-handoff-nonfunctional-requirements
kind: nonfunctional-requirements
schema: prd-forge/nonfunctional-requirements@1
title: Non-functional requirements
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 8
order: 90
score: 93
blocking: 0
graded: 2026-12-12
requirements:
  - id: NFR-001
    category: performance
    statement: >-
      The resuming worker sees the full pre-action view without waiting on the product.
    metric: >-
      Time from opening a ticket to seeing the pre-action view, excluding the smoke check's own run time
    target: p95 at most 5 seconds for a work log of 1,000 items
    source: >-
      The work log held 449 closed-item lines and 2 open items on 2026-12-12; 1,000 items is about twice that. Q-014, measured 2026-12-12: 187 handoff-marker comments in the 4 weeks ending 2026-12-12 (America/Chicago), 46.75 per week. The busiest day, 2026-11-25, named 11 distinct actors. Concurrent workers at one moment were not measured.
    measurement: >-
      Time 100 openings of fixture tickets on a log of 1,000 items, offline, and take the 95th percentile.
    priority: should
    applies_to: [FR-002, FR-007, FR-009, FR-010]
  - id: NFR-002
    category: scale
    statement: Merging and conflict detection hold for a busy board.
    metric: Branches merged at once with every conflict surfaced
    target: 20 branches touching the same 10 items, 0 conflicts missed
    source: >-
      Q-014, measured 2026-12-12: the busiest day of handoff-marker comments, 2026-11-25 America/Chicago, named 11 distinct actors across 53 comments. Concurrent branches at one moment were not measured. Issue 430's invariant is 4 subtasks. The target of 20 branches is a design ceiling above that day's 11 named actors, not a measured concurrency.
    measurement: >-
      Run the parallel-merge fixture with 20 branches and compare conflicts shown with the fixture's answer key.
    priority: should
    applies_to: [FR-014, FR-015]
  - id: NFR-003
    category: availability
    statement: >-
      A worker can resume without the network, from what the last sync brought back, and sees when that was.
    metric: Share of cold-start fixture runs completed with no network
    target: 100% of 40 runs
    source: >-
      Issue 430 comment 7624861457: the fixture runs with no transcript and no network. The pilot is release 1 on the planning board, from the indicative exit 2027-03-31 through 2027-04-30. 40 runs is NFR-010's 4 variants times 10. Q-008's share is still unmeasured.
    measurement: >-
      Run all 40 cold-start runs (SC-001 to SC-004, 10 each) with the network disabled during the release 1 pilot, 2027-03-31 through 2027-04-30.
    priority: must
    applies_to: [FR-007, FR-008, FR-009]
  - id: NFR-004
    category: retention
    statement: >-
      Compaction never removes what a ticket still needs, including its earlier checkpoints.
    metric: >-
      Checkpoints (current and earlier), open conflicts, unresolved blockers, unsynced changes and referenced prerequisites lost across nightly compactions
    target: 0 lost across 30 consecutive nightly compactions
    source: >-
      Issue 430: never prune open work, unresolved handoffs or conflicts, referenced prerequisites that cannot be recovered, or unsynced events. 30 nights is one month of nightly runs, about twice the 14-day window Q-004 proposes.
    measurement: >-
      Run 30 compactions on the fixture log and compare each open item's checkpoint, conflicts and prerequisites before and after.
    priority: must
    applies_to: [FR-007, FR-017]
  - id: NFR-005
    category: durability
    statement: "A closed ticket's last checkpoint remains recoverable."
    metric: Closed tickets whose last checkpoint cannot be found
    target: >-
      0 found missing on day 7 after closing, inside the 14-day window Q-004 proposes (provisional), and 0 on day 30, from the archive
    source: >-
      Issue 430 retention direction; the 14-day window is Q-004's first option and is provisional until Q-004 is decided.
    measurement: >-
      For 20 tickets closed in the pilot, look up the last checkpoint on day 7 after closing, and again on day 30 from the archive.
    priority: must
    applies_to: [FR-011]
  - id: NFR-006
    category: security
    statement: A checkpoint never carries a secret.
    metric: Secret values found in checkpoints and Resume here sections
    target: 0 in the pilot
    source: Ticket bodies are readable by everyone with tracker access.
    measurement: >-
      Scan every checkpoint written in the pilot for credential and token patterns, and review a sample of 20 by hand.
    priority: must
    applies_to: [FR-001, FR-003]
  - id: NFR-007
    category: privacy
    statement: A checkpoint carries only its listed parts, never transcript text.
    metric: Checkpoints containing text beyond the listed parts
    target: 0 in the pilot
    source: >-
      Issue 430: humans steer without reading an agent transcript; transcripts may hold private context.
    measurement: Review every checkpoint in the pilot against the parts FR-001 lists.
    priority: must
    applies_to: [FR-001]
  - id: NFR-008
    category: accessibility
    statement: Every report reads correctly as plain text, top to bottom.
    metric: >-
      Pieces of information conveyed only by color, position, layout or order across the 9 reports
    target: >-
      0, per WCAG 2.2 success criteria 1.3.1 Info and Relationships, 1.3.2 Meaningful Sequence, 1.3.3 Sensory Characteristics and 1.4.1 Use of Color, applied to plain-text reports through WCAG2ICT
    source: >-
      WCAG 2.2, W3C Recommendation, current version 12 December 2024 (first published 5 October 2023), and the W3C note WCAG2ICT for non-web content.
    measurement: >-
      Read each of the reports WF-001 to WF-009 aloud with a screen reader and list anything lost.
    priority: must
  - id: NFR-009
    category: observability
    statement: Every overwrite, conflict and duplicate shows in the run that caused it.
    metric: >-
      Overwrites, conflicts and duplicates missing from their run's report, across the fixtures
    target: "0"
    source: Problems P-002 to P-004.
    measurement: >-
      Run the round-trip suite (20 runs), the parallel-merge suite (24 orders) and the race fixture (50 runs), and compare each run's report with its answer key.
    priority: must
    applies_to: [FR-004, FR-005, FR-006, FR-015, FR-018, FR-026]
  - id: NFR-010
    category: accuracy
    statement: Evidence and approvals are marked current or stale correctly.
    metric: Wrong current or stale markings across the cold-start fixtures
    target: 0 in 40 runs
    source: >-
      Problem P-005; 40 runs is the 4 variants of O-001's fixture times 10.
    measurement: >-
      Run the 4 cold-start variants (SC-001 to SC-004) 10 times each and score every current or stale marking against the answer key.
    priority: must
    applies_to: [FR-002, FR-010, FR-019]
not_applicable:
  - category: localisation
    reason: >-
      The board and its trackers work in English only; revisit if a client board needs another language.
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-wireframes, kind: wireframes, path: ./08-wireframes.md, title: "Wireframes" }
  next: { id: harness-handoff-constraints, kind: constraints, path: ./10-constraints.md, title: "Constraints" }
  related:
    - { id: harness-handoff-personas, kind: personas, path: ./04-personas.md, title: "Users and personas" }
    - { id: harness-handoff-constraints, kind: constraints, path: ./10-constraints.md, title: "Constraints" }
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
