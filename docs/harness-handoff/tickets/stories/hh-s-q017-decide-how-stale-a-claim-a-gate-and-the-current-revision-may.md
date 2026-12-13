---
id: HH-S-Q017
title: "Decide how stale a claim, a gate, and the current revision may be when resuming offline"
level: story
kind: triage
milestone: REL-001
parent: HH-E-001
status: todo
priority: P1
requirements:
  - FR-009
questions:
  - Q-017
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/38"
---

# HH-S-Q017 Decide how stale a claim, a gate, and the current revision may be when resuming offline

As a sponsor, I want a recorded staleness rule: as of the last sync, or no older than a set number of hours, so that an offline resume knows when it must stop and sync.

The sponsor, Richard Hightower, chose that the pre-action view's as-of line stands alone on 2026-12-13.

This is a decision spike for Q-017. Decider: Richard Hightower, sponsor. By: 2027-01-31.

Until this is answered, FR-009 shows the last-sync time and does not invent a maximum age. NFR-003 requires the cold start to finish with no network.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430).

## Acceptance

The sponsor, Richard Hightower, chose that the pre-action view's as-of line stands alone on 2026-12-13.

- Given the sponsor's choice, when a builder opens the decision, then the pre-action view's 'as of' line either stands alone or also names a maximum age.

## Trace

- Question: Q-017
- Requirements affected: FR-009
- Parent: HH-E-001

## Tasks

- HH-T-Q017
