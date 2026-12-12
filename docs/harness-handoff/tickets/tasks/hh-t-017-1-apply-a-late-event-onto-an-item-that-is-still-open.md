---
id: HH-T-017-1
title: "Apply a late event onto an item that is still open"
level: task
kind: feature
milestone: REL-002
parent: HH-S-017
status: todo
priority: P2
requirements:
  - FR-017
journey_stage: ST-009
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/71"
---

# HH-T-017-1 Apply a late event onto an item that is still open

A change written before compaction still lands on an open item, with its author. Nightly compaction is assumed green (D-002).

Parent story: HH-S-017. Proves FR-017.

**Design:** `docs/harness-handoff/design/parallel-safety.md`

## Done when

- The behavior in the first acceptance bullet of HH-S-017 holds.
- The story's definition of done for FR-017 still holds.

## Trace

- Requirement: FR-017
- Parent: HH-S-017
- Epic: HH-E-002
