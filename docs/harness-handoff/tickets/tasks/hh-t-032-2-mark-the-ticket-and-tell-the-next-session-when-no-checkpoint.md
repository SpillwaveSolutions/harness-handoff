---
id: HH-T-032-2
title: "Mark the ticket and tell the next session when no checkpoint was recorded"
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
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/161"
---

# HH-T-032-2 Mark the ticket and tell the next session when no checkpoint was recorded

Landed. With `--record` each ticket without a checkpoint gets a `checkpoint_missing` mark. `worklog show` leads with "no checkpoint" and the session end that left it; the next checkpoint clears the mark. The SessionEnd hook runs the check with `--record`, and the SessionStart doctor names every in-progress ticket still marked.

Parent story: HH-S-032. Proves FR-032.

## Done when

- After a session ends with no checkpoint on a changed in-progress ticket, `worklog show` starts with "no checkpoint" and the next session's doctor names it.
- A later checkpoint clears the mark.
- Running the check twice writes one mark.

Proof: `tests/test_session_check.py`.

## Trace

- Requirement: FR-032
- Parent: HH-S-032
- Epic: HH-E-001
