---
id: HH-T-003-1
title: "Render the checkpoint as a delimited Resume here section"
level: task
kind: feature
milestone: REL-001
parent: HH-S-003
status: done
priority: P1
requirements:
  - FR-003
journey_stage: ST-002
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/43"
---

# HH-T-003-1 Render the checkpoint as a delimited Resume here section

Landed. Sync writes a delimited Resume here block into the tracker body: author, time, baseline, the full artifact link and revision, one next action or a linked blocker, and evidence with the revision each row ran on. The local description does not keep that block. WF-001 is the picture.

Parent story: HH-S-003. Proves FR-003.

**Design:** `docs/harness-handoff/design/resume-here-sync.md`

## Done when

- The behavior in the first acceptance bullet of HH-S-003 holds.
- The story's definition of done for FR-003 still holds.

## Trace

- Requirement: FR-003
- Parent: HH-S-003
- Epic: HH-E-001
