---
id: HH-S-Q005
title: "Decide whether a close must cite evidence whenever the item has acceptance criteria"
level: story
kind: triage
milestone: REL-002
parent: HH-E-002
status: todo
priority: P1
requirements:
  - FR-028
  - FR-020
questions:
  - Q-005
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/35"
---

# HH-S-Q005 Decide whether a close must cite evidence whenever the item has acceptance criteria

As a sponsor, I want a recorded yes or no for evidence on close, so that the close command knows whether a missing citation is a refusal.

The sponsor, Richard Hightower, chose that a close requires a citation for the revision closed on 2026-12-13.

This is a decision spike for Q-005. Decider: Richard Hightower, sponsor. By: 2027-01-15.

FR-028 already refuses a parent close on open or stale subtasks. This question is whether every close, not only a parent's, must cite evidence.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430).

## Acceptance

The sponsor, Richard Hightower, chose that a close requires a citation for the revision closed on 2026-12-13.

- Given the sponsor's choice, when a builder opens the decision, then close either requires a citation for the revision closed or it does not, and FR-028 still refuses stale parent closes either way.

## Trace

- Question: Q-005
- Requirements affected: FR-028, FR-020
- Parent: HH-E-002

## Tasks

- HH-T-Q005
