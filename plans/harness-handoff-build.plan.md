---
name: Harness Handoff build
overview: >-
  Build queue for SpillwaveSolutions/harness-handoff after wiki_ticket_sdd v0.24.14.
  Derived from PRD 0.4.0, docs/harness-handoff/design/, docs/harness-handoff/tech-docs/,
  and docs/harness-handoff/tickets/. The earlier file
  plans/harness-handoff-implementation.plan.md stays as written. This file is the one to follow.
cursor:
  subagentId: "bc-b707d883-558a-5222-94f0-0db9fcbef0a0"
todos:
  - id: q002
    content: "Q-002 recorded. Code tree is this repo. Base is wiki_ticket_sdd v0.24.14."
    status: completed
  - id: hh-t-001-1
    content: "HH-T-001-1 (#39) validate and store a checkpoint. Shipped in wiki_ticket_sdd v0.24.14."
    status: completed
  - id: import-base
    content: "Import wiki_ticket_sdd at 5964d42 (tag v0.24.14 plus the design-freeze merge) into this repo. Keep checkpoint.py and its tests."
    status: pending
  - id: hh-t-001-2
    content: "HH-T-001-2 (#40) show the stored checkpoint in words. Then close HH-S-001 (#4)."
    status: pending
  - id: resume-here
    content: "HH-S-003, HH-S-006, HH-S-004, HH-S-005, HH-S-026. Resume here render, dry-run, both-sides conflict, correction, resolution."
    status: pending
  - id: cold-read
    content: "HH-S-007 and HH-S-008. Read the checkpoint offline. Re-run the smoke check."
    status: pending
  - id: before-acting
    content: "HH-S-002, HH-S-027, HH-S-009, HH-S-010. Evidence, prerequisites, gates and claim, verdicts."
    status: pending
  - id: act-or-stop
    content: "HH-S-011 and HH-S-012. Append after a permitted action. Record a linked blocker."
    status: pending
  - id: derive-missing
    content: "Draft tickets for FR-029, FR-030, and FR-032. They are in the PRD release and not in the ticket set."
    status: pending
  - id: rel-001-exit
    content: "REL-001 exit fixtures in tech-docs/acceptance-fixtures.md."
    status: pending
  - id: rel-002
    content: "REL-002 after REL-001 exits, unless Q-016 moves stories. HH-S-013 through HH-S-020 and HH-S-028."
    status: pending
  - id: rel-003
    content: "REL-003. HH-S-021, then HH-S-022 through HH-S-025 only if Q-006 keeps the annotation loop."
    status: pending
---

# Harness Handoff build

Follow this file. `plans/harness-handoff-implementation.plan.md` still says production code waits on Q-001 and Q-002. That wait is over. Do not edit that file's status fields. Do not edit `plans/harness-handoff-prd-forge.plan.md`.

Sources, in that order when they disagree:

1. PRD draft 0.4.0, `docs/harness-handoff/prd.md`, especially `08-functional-requirements.md`, `14-release-plan.md`, and `13-open-questions.md`.
2. Design notes in `docs/harness-handoff/design/` and the schema in `docs/harness-handoff/tech-docs/`.
3. Ticket files in `docs/harness-handoff/tickets/`. Those files still say PRD 0.3.0. Where 0.4.0 changed a requirement, re-derive the ticket before writing code.

GitHub issues are the tracker. The map is `docs/harness-handoff/tickets/README.md`.

## Q-002, recorded

Decided by Richard Hightower on 2026-12-12: cut a final release of Wiki Ticket SDD, then move all work to this repository.

- Choice: one-time move. Not more upstream changes in wiki_ticket_sdd, and not a fork that keeps merging from it.
- Repository: `SpillwaveSolutions/harness-handoff`.
- Base behavior: wiki_ticket_sdd tag `v0.24.14`, commit `cf7aab6c7b9beff2c61f9efe338bf421de141a7e`.
- Import commit: wiki_ticket_sdd `5964d42cae847e2c7d7cd257180e95c0b274330e`, which is that tag plus the design-freeze note. The freeze merge does not change the CLI.

Q-001 does not block the build. The sponsor already said not to wait on an approver.

This note is HH-T-Q002 (#95) and HH-S-Q002 (#32).

## Already done

HH-T-001-1 (#39), validate and store a checkpoint. `worklog checkpoint` is in wiki_ticket_sdd v0.24.14 (pull request 460). The issue is closed. Design: `docs/harness-handoff/design/checkpoint.md`. Schema: `docs/harness-handoff/tech-docs/checkpoint-schema.md`. FR-001's store and refuse bullets are covered there: one next action or one blocker, a full link, no secret, nothing stored on a refusal.

The import must keep `bin/wiki-ticket/checkpoint.py`, the `checkpoint` fold op, and `tests/test_checkpoint.py`.

## How a task is marked done

Do this for every task in the queue, in the same change that makes the acceptance true:

1. Open a pull request to `main`. Merge with a merge commit. Do not squash.
2. The test names the acceptance bullet from the task, the parent story, and the design note the ticket cites.
3. Set `status: done` on that ticket file in the same pull request.
4. After the merge, close the GitHub issue and point at the pull request.
5. Close the parent story only when every task under it is done. Leave the epic open until the release exit in `14-release-plan.md` holds.

A refusal that already shipped in v0.24.14 is not reimplemented. If a test in the imported tree already proves the bullet, mark that task done in the import pull request and name the test.

## Defaults until a question is answered

These stay as the earlier plan set them. Recording a different answer is the triage task, and it closes that task.

- Q-003 (#33, #96). Read the Resume here section back. FR-005's acceptance is read-back.
- Q-017 (#38, #101). Show claim, gates, and revision as of the last sync, with that time. FR-009.
- Q-004 (#34, #97). Keep the archive. NFR-005's window stands. Never delete the archive (C-004).
- Q-016 (#37, #100). Leave parallel-safety stories on REL-002.
- Q-005 (#35, #98) does not block REL-001. FR-028's stale-parent refusal stands either way.
- Q-006 (#36, #99) does not block HH-S-021.

Questions that are not tickets stay in the PRD: Q-001, Q-007 through Q-015.

## Queue

Each story after the ones it depends on. Design notes are the contract for that slice.

### 0. Import the base

No ticket. Copy the wiki_ticket_sdd tree at `5964d42` into this repo, keeping `docs/harness-handoff/` and `plans/`. Done when `tests/test_checkpoint.py` passes here and `worklog --version` prints 0.24.14.

### 1. Finish the checkpoint on the ticket

HH-T-001-2 (#40). Then close HH-S-001 (#4).

Design: `docs/harness-handoff/design/checkpoint.md`. Story acceptance in `tickets/stories/hh-s-001-record-a-checkpoint-on-the-ticket.md`. Wireframe WF-001.

The ticket shows the checkpoint that was stored, in words: the time, the worker, the next action or the blocker, the revision, and the baseline result. A refused write leaves the previous checkpoint's words unchanged. A ticket with no checkpoint reads "no checkpoint: ask the coordinator" and invents no next action (FR-007's empty case can land with this slice; the rest of FR-007 is HH-S-007).

### 2. Resume here

Design: `docs/harness-handoff/design/resume-here-sync.md`. Mechanism: `docs/harness-handoff/tech-docs/sync-and-fold.md`.

1. HH-S-003 (#6). Render a delimited Resume here section (#43). Leave the local checkpoint alone when the tracker is unreachable (#44).
2. HH-S-006 (#9). Preview every field a sync would replace (#49). Say when a sync replaces nothing (#50).
3. HH-S-004 (#7). Hash the block and open a both-sides conflict (#45). Push a worker-only change with no conflict (#46).
4. HH-S-005 (#8). Ingest a tracker-only correction (#47). A missing Resume here section is a conflict (#48).
5. HH-S-026 (#29). Resolve without dropping either text (#89). Refuse a resolution that has no reason (#90). FR-030 (keep the text that was not chosen, as a note) has no ticket yet. Cover it when the missing tickets are drafted, in this slice, before calling the story done.

### 3. Cold read

Design: `docs/harness-handoff/design/cold-start.md`.

1. HH-S-007 (#10). Read the latest checkpoint offline after compaction and a round trip (#51). Refuse to invent a next action when none exists (#52).
2. HH-S-008 (#11). Re-run the recorded smoke check at the recorded revision (#53). Show baseline green or baseline red (#54).

### 4. Before acting

Same design note.

1. HH-S-002 (#5). Mark evidence current or stale against the current revision (#41). Show an empty evidence list plainly (#42).
2. HH-S-027 (#30). Resolve open, closed, and archived prerequisites (#91). Name the unfinished one and block the next action (#92). D-003 is the archived-prerequisite behavior already in v0.24.14. This story is the checkpoint view of it.
3. HH-S-009 (#12). Show gates and a claim mismatch with their links (#55). Stamp them with the last sync time (#56). FR-029 (whether the next action is permitted) has no ticket yet. It belongs here once drafted.
4. HH-S-010 (#13). Bind each verdict and approval to one revision (#57). A revision-less verdict covers nothing (#58).

### 5. Act or stop

Design: `docs/harness-handoff/design/checkpoint.md`.

1. HH-S-011 (#14). Append a checkpoint after a permitted action, keeping the earlier one (#59). Refuse a next-action write from a worker who does not hold the claim (#60). The claim refusal already exists in v0.24.14. Mark #60 done only if the imported test proves that bullet.
2. HH-S-012 (#15). Record a blocker without holding the claim (#61). Refuse a blocker that has no link (#62). The missing-link refusal already exists in v0.24.14. Same rule as #60.

### 6. Tickets the PRD added after the ticket set

PRD 0.4.0 and `14-release-plan.md` put these on REL-001, and no file under `tickets/` traces them:

- FR-029. See whether the next action is permitted before acting.
- FR-030. Keep the Resume here text that was not chosen, as a note.
- FR-032. Ask for a checkpoint when a session ends.

Draft the story and tasks from the requirement text, then build them in the slices named above. FR-032 is last in REL-001, after checkpoints are being recorded. Do not start REL-002 to avoid writing them.

### 7. REL-001 exit

From `docs/harness-handoff/tech-docs/acceptance-fixtures.md` and `14-release-plan.md`:

- Cold-start fixture: at least 9 of 10 runs correct on each variant, zero gates passed, zero completed work redone.
- Round-trip fixture: zero lost edits in 20 of 20 runs.

D-004 (a real claim link) and D-005 (a fake tracker with lag and body edits) are requested in the PRD. The first tasks do not build them. The exit fixtures are not honest until those exist. Say so in the exit note rather than scoring a fixture that cannot see them.

Close HH-E-001 (#1) only when that exit holds.

## REL-002

Target in the PRD: 2027-06-30, indicative. Start after REL-001 exits, unless Q-016 moves a story forward.

Design: `docs/harness-handoff/design/parallel-safety.md`.

1. HH-S-013 (#16). Subtasks with an empty checkpoint (#63, #64).
2. HH-S-014 (#17), HH-S-015 (#18), HH-S-016 (#19), HH-S-017 (#20). Distinct fields, same-field conflicts, resolution, late events (#65 through #72). FR-031 is the closed-item half of HH-S-017.
3. HH-S-018 (#21). Duplicate report in the same run (#73, #74). Depends on HH-S-006 and on D-005.
4. HH-S-019 (#22), HH-S-020 (#23), HH-S-028 (#31). Reviewer evidence, parent-close view, refuse a close on an open or stale child (#75 through #78, #93, #94).

Exit: zero lost edits in all 24 merge orders; zero unreported duplicates in 50 runs; 100 percent of pilot closures cite current evidence.

Q-005 is recorded before the pilot-audit half of that exit, because it decides whether every close must cite evidence. The refusal in HH-S-028 does not wait on it.

## REL-003

Target in the PRD: 2027-09-30, indicative.

HH-S-021 (#24) can start once REL-001 is recording handoffs and blockers. It does not add a log. Design: `docs/harness-handoff/design/sponsor-steering.md`. Tasks #79 and #80.

Q-006 decides whether HH-S-022 through HH-S-025 (#25 through #28, tasks #81 through #88) stay in this release. If they do, the order is note, proposed change, sponsor decision, republish. Exit: zero unresolved annotations lost across at least three republishes.

## Trace

| Epic | Release | Requirements |
| --- | --- | --- |
| HH-E-001 | REL-001 | FR-001 through FR-012, FR-026, FR-027, FR-029, FR-030, FR-032 |
| HH-E-002 | REL-002 | FR-013 through FR-020, FR-028, FR-031 |
| HH-E-003 | REL-003 | FR-021 through FR-025 |
