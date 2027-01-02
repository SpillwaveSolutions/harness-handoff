---
id: HH-S-010
title: "See every verdict and approval with the revision it covers"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-010
journey_stage: ST-005
objective: O-004
scope: IN-005
persona: PER-001
depends_on:
  - HH-S-007
wireframes:
  - WF-002
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/13"
---

# HH-S-010 See every verdict and approval with the revision it covers

As a resuming worker, I want to see every verdict and approval with the revision it covers, so that no verdict or approval is carried forward to work nobody reviewed.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-010 (IN-005, ST-005, O-004).

**Design:** `docs/harness-handoff/design/cold-start.md`

**Wireframes:** WF-002

## Acceptance

- Given a passing verdict on 8996527e and a current revision a41c0d2, when the resuming worker reads the checkpoint, then it sees 'verdict at 8996527e; a41c0d2 not reviewed'.
- Given the sponsor's approval of a41c0d2 and a current revision a41c0d2, when the resuming worker reads the checkpoint, then it sees 'approved by the sponsor at a41c0d2'.
- Given a verdict recorded with no revision, when the resuming worker reads the checkpoint, then it sees 'verdict: revision unknown' and the verdict covers nothing.

## Definition of done

- Non-functional: NFR-001, NFR-008, NFR-010.
- Constraints: C-001.
- Decision rights: TR-005.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-010
- Journey stage: ST-005
- Scope: IN-005
- Objective: O-004
- Persona: PER-001 (resuming worker)
- Parent: HH-E-001
- Depends on: HH-S-007

## Tasks

- HH-T-010-1
- HH-T-010-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
