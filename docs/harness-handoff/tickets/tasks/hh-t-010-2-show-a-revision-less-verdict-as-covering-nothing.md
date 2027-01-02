---
id: HH-T-010-2
title: "Show a revision-less verdict as covering nothing"
level: task
kind: feature
milestone: REL-001
parent: HH-S-010
status: done
priority: P1
requirements:
  - FR-010
journey_stage: ST-005
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/58"
---

# HH-T-010-2 Show a revision-less verdict as covering nothing

A verdict with no revision reads 'verdict: revision unknown' and does not satisfy a gate. An agent verdict is never shown as the sponsor's approval (C-001, TR-005).

Parent story: HH-S-010. Proves FR-010.

**Design:** `docs/harness-handoff/design/cold-start.md`

## Done when

- The remaining acceptance bullets of HH-S-010 hold.
- The story's definition of done for FR-010 still holds.

## Trace

- Requirement: FR-010
- Parent: HH-S-010
- Epic: HH-E-001
