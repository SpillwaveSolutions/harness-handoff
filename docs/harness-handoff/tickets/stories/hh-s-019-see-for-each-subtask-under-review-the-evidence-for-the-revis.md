---
id: HH-S-019
title: "See, for each subtask under review, the evidence for the revision named in the review request"
level: story
kind: feature
milestone: REL-002
parent: HH-E-002
status: done
priority: P2
requirements:
  - FR-019
journey_stage: ST-011
objective: O-004
scope: OUT-001
persona: PER-005
depends_on:
  - HH-S-002
wireframes:
  - WF-005
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/22"
---

# HH-S-019 See, for each subtask under review, the evidence for the revision named in the review request

As a reviewer, I want to see, for each subtask under review, the evidence for the revision named in the review request, so that the verdict is about exactly the revision under review.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-019 (OUT-001, ST-011, O-004).

**Design:** `docs/harness-handoff/design/parallel-safety.md`

**Wireframes:** WF-005

## Acceptance

- Given a review request for revision a41c0d2 and evidence from 8996527e, when the reviewer opens the subtask, then that evidence is marked stale.
- Given no evidence for the requested revision, when the reviewer opens the subtask, then it sees 'no evidence for a41c0d2'.

## Definition of done

- Non-functional: NFR-008, NFR-010.
- Constraints: C-002.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-019
- Journey stage: ST-011
- Scope: OUT-001
- Objective: O-004
- Persona: PER-005 (reviewer)
- Parent: HH-E-002
- Depends on: HH-S-002

## Tasks

- HH-T-019-1
- HH-T-019-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
