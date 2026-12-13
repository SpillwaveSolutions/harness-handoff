---
id: HH-S-Q002
title: "Decide whether Harness Handoff is a fork or an upstream change"
level: story
kind: triage
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-001
questions:
  - Q-002
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/32"
---

# HH-S-Q002 Decide whether Harness Handoff is a fork or an upstream change

Decided 2026-12-12. One-time move into `SpillwaveSolutions/harness-handoff`, base wiki_ticket_sdd `v0.24.14`. The record is `plans/harness-handoff-build.plan.md`.

As a sponsor, I want a recorded choice of fork or upstream, including the repository and the base commit, so that release 1 has one tree to build in.

This is a decision spike for Q-002. Decider: Richard Hightower, sponsor. By: 2027-01-15.

Gates every story in HH-E-001, HH-E-002, and HH-E-003, because it chooses the repository the code lands in.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430).

## Acceptance

- Given the sponsor's choice, when a builder opens the decision, then it names fork or upstream, the repository, and the base commit, and it does not start production code before that.

## Trace

- Question: Q-002
- Requirements affected: FR-001
- Parent: HH-E-001

## Tasks

- HH-T-Q002
