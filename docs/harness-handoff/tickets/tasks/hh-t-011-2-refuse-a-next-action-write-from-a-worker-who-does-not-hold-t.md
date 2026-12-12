---
id: HH-T-011-2
title: "Refuse a next-action write from a worker who does not hold the claim"
level: task
kind: feature
milestone: REL-001
parent: HH-S-011
status: todo
priority: P1
requirements:
  - FR-011
journey_stage: ST-006
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/60"
---

# HH-T-011-2 Refuse a next-action write from a worker who does not hold the claim

The refusal says 'claim held by' and names the holder, and tells the worker it may record a blocker instead.

Parent story: HH-S-011. Proves FR-011.

**Design:** `docs/harness-handoff/design/checkpoint.md`

## Done when

- The remaining acceptance bullets of HH-S-011 hold.
- The story's definition of done for FR-011 still holds.

## Trace

- Requirement: FR-011
- Parent: HH-S-011
- Epic: HH-E-001
