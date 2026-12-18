---
id: HH-T-032-1
title: "Name each in-progress ticket a session changed, and whether it has a checkpoint"
level: task
kind: feature
milestone: REL-001
parent: HH-S-032
status: done
priority: P1
requirements:
  - FR-032
journey_stage: ST-001
prd: docs/harness-handoff/prd.md
prd_version: "0.4.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/160"
---

# HH-T-032-1 Name each in-progress ticket a session changed, and whether it has a checkpoint

Landed. `worklog session-check` reads the events the session added to `.work/todo.jsonl` since the commit it started from (`--since`, else the session registry's base for `--session`, else HEAD). Each ticket still in progress among them "has a checkpoint recorded in this session" or has "no checkpoint"; the command exits 1 when any has none.

Parent story: HH-S-032. Proves FR-032.

## Done when

- A changed ticket with a checkpoint from the session is named as having one and not asked about again.
- A changed ticket with none is named, and the check exits 1.
- An untouched, closed or todo ticket is not asked about.

Proof: `tests/test_session_check.py`.

## Trace

- Requirement: FR-032
- Parent: HH-S-032
- Epic: HH-E-001
