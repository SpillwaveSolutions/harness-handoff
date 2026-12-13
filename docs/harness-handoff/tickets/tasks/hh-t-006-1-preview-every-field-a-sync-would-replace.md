---
id: HH-T-006-1
title: "Preview every field a sync would replace"
level: task
kind: feature
milestone: REL-001
parent: HH-S-006
status: done
priority: P1
requirements:
  - FR-006
journey_stage: ST-002
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/49"
---

# HH-T-006-1 Preview every field a sync would replace

Landed. A dry run names each tracker field that would change, including the ticket text and the Resume here section, with the old value and the new value, and writes nothing.

Parent story: HH-S-006. Proves FR-006.

**Design:** `docs/harness-handoff/design/resume-here-sync.md`

## Done when

- The behavior in the first acceptance bullet of HH-S-006 holds.
- The story's definition of done for FR-006 still holds.

## Trace

- Requirement: FR-006
- Parent: HH-S-006
- Epic: HH-E-001
