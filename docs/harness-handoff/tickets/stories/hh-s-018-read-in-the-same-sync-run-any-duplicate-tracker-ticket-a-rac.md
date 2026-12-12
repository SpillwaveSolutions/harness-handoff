---
id: HH-S-018
title: "Read, in the same sync run, any duplicate tracker ticket a race created"
level: story
kind: feature
milestone: REL-002
parent: HH-E-002
status: todo
priority: P2
requirements:
  - FR-018
journey_stage: ST-010
objective: O-003
scope: OUT-001
persona: PER-004
depends_on:
  - HH-S-006
wireframes:
  - WF-003
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/21"
---

# HH-S-018 Read, in the same sync run, any duplicate tracker ticket a race created

As a coordinator, I want to read, in the same sync run, any duplicate tracker ticket a race created, so that duplicates are caught the day they happen.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-018 (OUT-001, ST-010, O-003).

**Design:** `docs/harness-handoff/design/resume-here-sync.md`

**Wireframes:** WF-003

## Acceptance

- Given two sync runs both created a ticket for one item, when the second run ends, then its report names both tickets and the proposed survivor.
- Given the tracker cannot list tickets during the run, when it ends, then the report says duplicates could not be checked.

## Definition of done

- Non-functional: NFR-008, NFR-009.
- Decision rights: TR-009.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-018
- Journey stage: ST-010
- Scope: OUT-001
- Objective: O-003
- Persona: PER-004 (coordinator)
- Parent: HH-E-002
- Depends on: HH-S-006

## Tasks

- HH-T-018-1
- HH-T-018-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
