---
id: HH-S-030
title: "Keep the Resume here text that was not chosen, as a note on the ticket"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-030
journey_stage: ST-002
objective: O-002
persona: PER-002
prd: docs/harness-handoff/prd.md
prd_version: "0.4.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/158"
---

# HH-S-030 Keep the Resume here text that was not chosen, as a note on the ticket

Landed with HH-S-026 (#29, #89). Filed under the build plan's `derive-missing` step.

As a holding worker, I want the Resume here text that was not chosen kept as a note on the ticket, with who wrote it, so that neither text from a Resume here conflict is lost.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-030 (ST-002, O-002).

**Design:** `docs/harness-handoff/design/resume-here-sync.md`

## Acceptance

- Given a resolved Resume here conflict, when the next reader opens the ticket, then the text that was not chosen is still visible as a note, with who wrote it.
- Given a resolution that drops the other text, when the holding worker records it, then it is refused with 'keep the other text as a note'.

## Proof

`tests/test_dispatch.py` asserts "The other text is kept as a note." on the next read and the refusal "keep the other text as a note".

## Trace

- Requirement: FR-030
- Journey stage: ST-002
- Objective: O-002
- Persona: PER-002 (holding worker)
- Parent: HH-E-001

Derived from PRD draft 0.4.0.
