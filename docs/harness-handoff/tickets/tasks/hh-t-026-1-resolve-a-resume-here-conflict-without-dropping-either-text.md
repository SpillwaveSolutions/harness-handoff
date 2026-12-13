---
id: HH-T-026-1
title: "Resolve a Resume here conflict without dropping either text"
level: task
kind: feature
milestone: REL-001
parent: HH-S-026
status: done
priority: P1
requirements:
  - FR-026
journey_stage: ST-002
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/89"
---

# HH-T-026-1 Resolve a Resume here conflict without dropping either text

Landed. The chosen text becomes the section. The other text is kept as a note, with who wrote it. The sync report records who chose and why. A resolution that would drop a text is refused.

Parent story: HH-S-026. Proves FR-026.

**Design:** `docs/harness-handoff/design/resume-here-sync.md`

## Done when

- The behavior in the first acceptance bullet of HH-S-026 holds.
- The story's definition of done for FR-026 still holds.

## Trace

- Requirement: FR-026
- Parent: HH-S-026
- Epic: HH-E-001
