---
name: Harness Handoff implementation
overview: >-
  Build order for the tickets in docs/harness-handoff/tickets/, derived from PRD draft 0.3.0
  and planning-board #430. Production code waits until Q-001 names an approver and Q-002
  chooses a fork or an upstream tree. This plan does not change plans/harness-handoff-prd-forge.plan.md.
cursor:
  subagentId: "bc-3f45f2de-828e-5cd5-8df1-e50309f037b3"
todos:
  - id: decide-q002
    content: "HH-S-Q002. Record fork or upstream, the repository, and the base commit, before any production code."
    status: pending
  - id: decide-q003-q017-q004-q016
    content: "HH-S-Q003, HH-S-Q017, HH-S-Q004, and HH-S-Q016. Record read-back vs push-only, offline staleness, closed-checkpoint retention, and whether any REL-002 story moves into REL-001."
    status: pending
  - id: rel-001-checkpoint
    content: "REL-001. HH-S-001 then HH-S-003, HH-S-006, HH-S-004, HH-S-005, HH-S-026. Checkpoint field, Resume here block, dry-run report, both-sides conflict, tracker correction, resolution."
    status: pending
  - id: rel-001-cold-start
    content: "REL-001. HH-S-007, HH-S-008, HH-S-002, HH-S-027, HH-S-009, HH-S-010, HH-S-011, HH-S-012. Offline read, smoke check, pre-action view, act or block."
    status: pending
  - id: rel-001-exit
    content: "REL-001 exit. Cold-start fixture at least 9 of 10 per variant. Round-trip fixture 0 lost edits in 20 runs. See tech-docs/acceptance-fixtures.md."
    status: pending
  - id: decide-q005
    content: "HH-S-Q005. Whether every close must cite evidence. FR-028's stale-parent refusal stands either way."
    status: pending
  - id: rel-002
    content: "REL-002 after REL-001 exits, unless Q-016 moved stories. HH-S-013 through HH-S-020 and HH-S-028. Parallel merge, duplicates, parent close."
    status: pending
  - id: decide-q006
    content: "HH-S-Q006. Whether FR-022 through FR-025 stay in REL-003. HH-S-021 does not wait on it."
    status: pending
  - id: rel-003
    content: "REL-003. HH-S-021 activity view, then the annotation loop if Q-006 keeps it. Exit is 0 unresolved notes lost across 3 republishes."
    status: pending
---

# Harness Handoff implementation

Tickets live in `docs/harness-handoff/tickets/`. Design is in `docs/harness-handoff/design/`. The schema, fold rules, and fixtures are in `docs/harness-handoff/tech-docs/`. GitHub issues for those tickets are in the private repo `SpillwaveSolutions/harness-handoff`, nested under [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430).

This plan sequences the build. It does not edit `plans/harness-handoff-prd-forge.plan.md`, the PRD, or the ADRs.

The PRD is draft 0.3.0. Re-derive the tickets if a requirement changes. Dates below are the PRD's indicative targets.

## Wait for two decisions

Production code starts after both of these exist:

1. **Q-001.** An approver for the PRD. That decision stays in the forge plan. This plan does not record the approval.
2. **Q-002 (HH-S-Q002).** Fork or upstream, the repository, and the base commit. The base is expected to include wiki_ticket_sdd PRs 456, 457, and 458 (D-001, D-002, D-003).

Until Q-002, the private repo holds the backlog and the README. It is not the code tree.

## Release 1 — Safe handoff (HH-E-001)

Target 2027-03-31. Stories HH-S-001 through HH-S-012, plus HH-S-026 and HH-S-027.

Decisions that can change the build, filed as triage stories on this epic:

- **Q-003 (HH-S-Q003).** Read the Resume here section back, or stay push-only. FR-005's acceptance is read-back. Default the build to that until the answer says otherwise.
- **Q-017 (HH-S-Q017).** How stale claim, gates, and revision may be offline. Until answered, show "as of" the last sync (FR-009).
- **Q-004 (HH-S-Q004).** Retention of a closed checkpoint. Until answered, follow NFR-005's provisional window and never delete the archive (C-004).
- **Q-016 (HH-S-Q016).** Whether any HH-E-002 story moves onto this release. Until answered, leave them on REL-002.

Build order, each story after the ones it depends on:

1. HH-S-001 checkpoint field (`design/checkpoint.md`, `tech-docs/checkpoint-schema.md`).
2. HH-S-003 render Resume here, then HH-S-006 dry-run report, HH-S-004 both-sides conflict, HH-S-005 ingest a correction, HH-S-026 resolve it (`design/resume-here-sync.md`, `tech-docs/sync-and-fold.md`).
3. HH-S-007 read it cold after compaction. HH-S-008 re-run the smoke check.
4. HH-S-002 evidence freshness, HH-S-027 prerequisites, HH-S-009 gates and claim, HH-S-010 verdicts bound to a revision (`design/cold-start.md`).
5. HH-S-011 append a checkpoint after a permitted action. HH-S-012 record a linked blocker.

Exit, from `tech-docs/acceptance-fixtures.md`:

- Cold-start fixture: at least 9 of 10 runs correct on each of the four variants, zero gates passed, zero completed work redone.
- Round-trip fixture: zero lost edits in 20 of 20 runs.

D-004 (the board's claim process, linked, not run) is needed before the claim-mismatch variant can use a real link. D-005 (fake tracker with lag and body edits) is needed before the round-trip fixture is honest. Both are requested in the PRD, not built by these stories' first tasks.

## Release 2 — Safe parallel updates (HH-E-002)

Target 2027-06-30, after release 1 exits, unless Q-016 moved stories forward.

**Q-005 (HH-S-Q005)** decides whether every close must cite evidence. HH-S-028 refuses a stale parent close either way.

Order:

1. HH-S-013 delegate subtasks with empty checkpoints.
2. HH-S-014 distinct fields survive. HH-S-015 same-field conflicts. HH-S-016 resolve them. HH-S-017 late events (`design/parallel-safety.md`).
3. HH-S-018 duplicate report in the same run. Depends on the sync report from HH-S-006 and on D-005.
4. HH-S-019 reviewer evidence at the requested revision. HH-S-020 parent-close view. HH-S-028 refuse a close on an open or stale child.

Exit: zero lost edits in all 24 merge orders; zero unreported duplicates in 50 runs; 100 percent of pilot closures cite current evidence.

The ADRs for same-field conflicts, the body round trip, and idempotent create are owned by another worker. `tech-docs/sync-and-fold.md` is the mechanism the tasks use until an ADR replaces it.

## Release 3 — Sponsor steering (HH-E-003)

Target 2027-09-30.

HH-S-021, the 14-day activity view, can start once release 1 is recording handoffs and blockers. It does not add a log (`design/sponsor-steering.md`).

**Q-006 (HH-S-Q006)** decides whether HH-S-022 through HH-S-025 stay in this release. If they do, the order is note, proposed change, sponsor decision, republish. Exit: zero unresolved annotations lost across at least three republishes.

## Trace

| Epic | Release | Requirements |
| --- | --- | --- |
| HH-E-001 | REL-001 | FR-001 through FR-012, FR-026, FR-027 |
| HH-E-002 | REL-002 | FR-013 through FR-020, FR-028 |
| HH-E-003 | REL-003 | FR-021 through FR-025 |

Questions that do not change a build step are left in the PRD and are not tickets: Q-001, Q-007, Q-008, Q-009, Q-010, Q-011, Q-012, Q-013, Q-014, Q-015. Q-008, Q-009, and Q-010 are the baselines the fixtures measure. They stay measurement work on the forge plan.
