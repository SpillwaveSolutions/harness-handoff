---
id: HH-S-016
title: "Resolve a same-field conflict by choosing a value and recording who chose it and why"
level: story
kind: feature
milestone: REL-002
parent: HH-E-002
status: done
priority: P2
requirements:
  - FR-016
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
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/19"
---

# HH-S-016 Resolve a same-field conflict by choosing a value and recording who chose it and why

As a coordinator, I want to resolve a same-field conflict by choosing a value and recording who chose it and why, so that every disagreement ends with a named decision a reader can find.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-016 (OUT-001, ST-009, O-002).

**Design:** `docs/harness-handoff/design/parallel-safety.md`

**Wireframes:** WF-004

## Acceptance

- Given an open conflict, when the coordinator chooses a value with a reason, then the item shows the value and the conflict shows resolved, by whom and why.
- Given a choice with no reason, when the coordinator records it, then it is refused with 'give a reason'.

## Definition of done

- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-016
- Journey stage: ST-009
- Scope: OUT-001
- Objective: O-002
- Persona: PER-004 (coordinator)
- Parent: HH-E-002
- Depends on: HH-S-015

## Tasks

- HH-T-016-1
- HH-T-016-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
