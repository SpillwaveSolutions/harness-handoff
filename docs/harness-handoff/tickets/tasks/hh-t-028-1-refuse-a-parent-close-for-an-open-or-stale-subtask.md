---
id: HH-T-028-1
title: "Refuse a parent close for an open or stale subtask"
level: task
kind: feature
milestone: REL-002
parent: HH-S-028
status: todo
priority: P2
requirements:
  - FR-028
journey_stage: ST-012
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/93"
---

# HH-T-028-1 Refuse a parent close for an open or stale subtask

Keep the delivered open-child guard (D-001, PR 456) and extend it: a verdict that covers an older revision also refuses the close, and the report names that subtask.

Parent story: HH-S-028. Proves FR-028.

**Design:** `docs/harness-handoff/design/parallel-safety.md`

## Done when

- The behavior in the first acceptance bullet of HH-S-028 holds.
- The story's definition of done for FR-028 still holds.

## Trace

- Requirement: FR-028
- Parent: HH-S-028
- Epic: HH-E-002
