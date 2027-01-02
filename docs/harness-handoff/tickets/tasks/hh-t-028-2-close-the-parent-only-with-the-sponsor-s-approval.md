---
id: HH-T-028-2
title: "Close the parent only with the sponsor's approval"
level: task
kind: feature
milestone: REL-002
parent: HH-S-028
status: done
priority: P2
requirements:
  - FR-028
journey_stage: ST-012
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/94"
---

# HH-T-028-2 Close the parent only with the sponsor's approval

When every subtask is done on a current verdict and the sponsor approves, close the parent and record the sponsor's name and the date. An agent identity is not that approval (C-001). Q-005 asks whether every close must cite evidence; this story already refuses a close that rests on stale evidence.

Parent story: HH-S-028. Proves FR-028.

**Design:** `docs/harness-handoff/design/parallel-safety.md`

## Done when

- The remaining acceptance bullets of HH-S-028 hold.
- The story's definition of done for FR-028 still holds.

## Trace

- Requirement: FR-028
- Parent: HH-S-028
- Epic: HH-E-002
