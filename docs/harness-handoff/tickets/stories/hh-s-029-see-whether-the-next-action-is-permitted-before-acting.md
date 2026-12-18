---
id: HH-S-029
title: "See whether the next action is permitted before acting"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-029
journey_stage: ST-005
objective: O-001
persona: PER-001
prd: docs/harness-handoff/prd.md
prd_version: "0.4.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/157"
---

# HH-S-029 See whether the next action is permitted before acting

Landed with HH-S-009 in 0.25.0 and tightened in 0.25.1 (#145, #149, #152). Filed under the build plan's `derive-missing` step. Whether a not-permitted write is refused stays open on #149.

As a resuming worker, I want to see whether the next action is permitted before I act, so that I never act past a red baseline, stale evidence, an unfinished prerequisite, a pending gate or a claim mismatch.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-029 (ST-005, O-001).

**Design:** `docs/harness-handoff/design/cold-start.md`

## Acceptance

- Given a green baseline, current evidence, every prerequisite done, no pending gate and a matching claim, when the resuming worker reads the checkpoint, then the next action is shown as permitted.
- Given a pending gate or a claim mismatch, when the resuming worker reads the checkpoint, then the next action is shown as not permitted.

## Proof

`tests/test_preaction.py`: `test_a_clear_read_shows_the_next_action_permitted`, `test_a_pending_gate_is_named_with_its_link_and_time`, `test_a_claim_held_by_someone_else_is_named_and_not_permitted`.

## Trace

- Requirement: FR-029
- Journey stage: ST-005
- Objective: O-001
- Persona: PER-001 (resuming worker)
- Parent: HH-E-001

Derived from PRD draft 0.4.0.
