---
id: HH-T-014-1
title: "Keep distinct-field writes in either fold order"
level: task
kind: feature
milestone: REL-002
parent: HH-S-014
status: todo
priority: P2
requirements:
  - FR-014
journey_stage: ST-008
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/65"
---

# HH-T-014-1 Keep distinct-field writes in either fold order

A priority write and a title write on the same item both survive, and the combine report names who made each.

Parent story: HH-S-014. Proves FR-014.

**Design:** `docs/harness-handoff/design/parallel-safety.md`

## Done when

- The behavior in the first acceptance bullet of HH-S-014 holds.
- The story's definition of done for FR-014 still holds.

## Trace

- Requirement: FR-014
- Parent: HH-S-014
- Epic: HH-E-002
