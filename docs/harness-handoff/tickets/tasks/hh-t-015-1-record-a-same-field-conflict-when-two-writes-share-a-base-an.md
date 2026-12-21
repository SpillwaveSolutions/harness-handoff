---
id: HH-T-015-1
title: "Record a same-field conflict when two writes share a base and differ"
level: task
kind: feature
milestone: REL-002
parent: HH-S-015
status: done
priority: P2
requirements:
  - FR-015
journey_stage: ST-009
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/67"
---

# HH-T-015-1 Record a same-field conflict when two writes share a base and differ

Each field write carries the event it replaced. Fold records a conflict with both values, authors, and times, and applies neither, for every one of the 24 orders.

Parent story: HH-S-015. Proves FR-015.

**Design:** `docs/harness-handoff/design/parallel-safety.md`

## Done when

- The behavior in the first acceptance bullet of HH-S-015 holds.
- The story's definition of done for FR-015 still holds.

## Trace

- Requirement: FR-015
- Parent: HH-S-015
- Epic: HH-E-002
