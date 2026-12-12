---
id: HH-S-021
title: "See recent activity across tickets for a chosen window, 14 days by default"
level: story
kind: feature
milestone: REL-003
parent: HH-E-003
status: todo
priority: P2
requirements:
  - FR-021
journey_stage: ST-013
objective: O-005
scope: OUT-005
persona: PER-003
depends_on:
  - HH-E-001
wireframes:
  - WF-006
  - WF-008
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/24"
---

# HH-S-021 See recent activity across tickets for a chosen window, 14 days by default

As a sponsor, I want to see recent activity across tickets for a chosen window, 14 days by default, so that the sponsor catches up without reading transcripts.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-021 (OUT-005, ST-013, O-005).

**Design:** `docs/harness-handoff/design/sponsor-steering.md`

**Wireframes:** WF-006, WF-008

## Acceptance

- Given 3 handoffs in the last 14 days, when the sponsor asks for recent activity, then all 3 appear with their tickets and workers.
- Given no activity in the window, when the sponsor asks for recent activity, then it shows 'no handoffs, status changes or blockers in the last 14 days'.

## Definition of done

- Non-functional: NFR-008.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-021
- Journey stage: ST-013
- Scope: OUT-005
- Objective: O-005
- Persona: PER-003 (sponsor)
- Parent: HH-E-003
- Depends on: HH-E-001

## Tasks

- HH-T-021-1
- HH-T-021-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
