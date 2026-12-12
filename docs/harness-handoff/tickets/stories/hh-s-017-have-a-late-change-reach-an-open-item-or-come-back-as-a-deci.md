---
id: HH-S-017
title: "Have a late change reach an open item, or come back as a decision if the item has closed"
level: story
kind: feature
milestone: REL-002
parent: HH-E-002
status: todo
priority: P2
requirements:
  - FR-017
journey_stage: ST-009
objective: O-002
scope: OUT-001
persona: PER-004
depends_on:
  - HH-S-015
wireframes:
  - WF-004
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/20"
---

# HH-S-017 Have a late change reach an open item, or come back as a decision if the item has closed

As a coordinator, I want to have a late change reach an open item, or come back as a decision if the item has closed, so that the coordinator sees every late change either on its item or waiting for their decision.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-017 (OUT-001, ST-009, O-002).

**Design:** `docs/harness-handoff/design/parallel-safety.md`

**Wireframes:** WF-004

## Acceptance

- Given a change made 3 weeks ago to an item that is still open, when the coordinator combines that work, then the item shows the change and who made it.
- Given a change made 3 weeks ago to an item closed since, when the coordinator combines that work, then the change is not applied and the coordinator sees it as a decision naming the item, the change and its author.

## Definition of done

- Non-functional: NFR-004, NFR-008.
- Constraints: C-004.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-017
- Journey stage: ST-009
- Scope: OUT-001
- Objective: O-002
- Persona: PER-004 (coordinator)
- Parent: HH-E-002
- Depends on: HH-S-015

## Tasks

- HH-T-017-1
- HH-T-017-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
