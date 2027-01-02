---
id: HH-S-009
title: "See each pending gate and any claim mismatch, with a link, before acting"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-009
journey_stage: ST-005
objective: O-001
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
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/12"
---

# HH-S-009 See each pending gate and any claim mismatch, with a link, before acting

As a resuming worker, I want to see each pending gate and any claim mismatch, with a link, before acting, so that the resuming worker stops at a gate or claim it may not pass, instead of being refused mid-action.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-009 (IN-005, ST-005, O-001).

**Design:** `docs/harness-handoff/design/cold-start.md`

**Wireframes:** WF-002

## Acceptance

- Given the claim is held under another worker identity, when the resuming worker reads the checkpoint, then it sees 'claim mismatch', both identities and the link to the claim record, and the next action is shown as not permitted.
- Given a review of a41c0d2 is pending, when the resuming worker reads the checkpoint, then it sees 'gate pending: review of a41c0d2' with its link, and the next action is shown as not permitted.
- Given the claim and gates were last brought back at 09:45, when the resuming worker reads the checkpoint, then it sees 'as of 09:45' beside them.
- Given a green baseline, current evidence, every prerequisite done, no pending gate and a matching claim, when the resuming worker reads the checkpoint, then the next action is shown as permitted.

## Definition of done

- Non-functional: NFR-001, NFR-003, NFR-008.
- Decision rights: TR-006.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-009
- Journey stage: ST-005
- Scope: IN-005
- Objective: O-001
- Persona: PER-001 (resuming worker)
- Parent: HH-E-001
- Depends on: HH-S-007

## Tasks

- HH-T-009-1
- HH-T-009-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
