---
id: HH-S-015
title: "See a conflict whenever parallel work gives one field two different values"
level: story
kind: feature
milestone: REL-002
parent: HH-E-002
status: done
priority: P2
requirements:
  - FR-015
journey_stage: ST-009
objective: O-002
scope: OUT-001
persona: PER-004
depends_on:
  - HH-S-014
wireframes:
  - WF-004
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/18"
---

# HH-S-015 See a conflict whenever parallel work gives one field two different values

As a coordinator, I want to see a conflict whenever parallel work gives one field two different values, so that no worker's value is lost to merge order.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-015 (OUT-001, ST-009, O-002).

**Design:** `docs/harness-handoff/design/parallel-safety.md`

**Wireframes:** WF-004

## Acceptance

- Given two of four workers gave the parent two different titles, when the coordinator combines the four workers' changes in any of the 24 orders, then a conflict shows both titles and neither is applied silently.
- Given two workers set the same field to the same value, when their changes are combined, then no conflict is shown.

## Definition of done

- Non-functional: NFR-002, NFR-008, NFR-009.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-015
- Journey stage: ST-009
- Scope: OUT-001
- Objective: O-002
- Persona: PER-004 (coordinator)
- Parent: HH-E-002
- Depends on: HH-S-014

## Tasks

- HH-T-015-1
- HH-T-015-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
