# Plan: Harness Handoff

`/epcc-plan` reads the exploration, the PRD, and the technical requirements, and writes a plan. The plan already exists. This page points at it.

[plans/harness-handoff-build.plan.md](https://github.com/SpillwaveSolutions/harness-handoff/blob/main/plans/harness-handoff-build.plan.md) on `main` is the queue. Do not treat this page as a second queue. `/epcc-code` and `/epcc-commit` are not run for this documentation pass.

## 1. Objective

A worker who opens a ticket in a fresh session takes the one next action named there, or stops at a named blocker, with no transcript. REL-001 is that path. REL-002 and REL-003 wait until REL-001 exits, unless Q-016 moves a story.

## 2. Approach

Follow the build plan. When sources disagree, use them in this order: PRD draft 0.4.0, then the design notes and tech docs, then the ticket files. Ticket files still say PRD 0.3.0. Where 0.4.0 changed a requirement, re-derive the ticket before writing code.

This page is a record of the plan from December 2026. Releases 1 and 2 are finished. [GitHub Issues](https://github.com/SpillwaveSolutions/harness-handoff/issues) shows what is open now, and the generated roadmap is the [Roadmap](Roadmap) page. Issues that are not in the build plan are under Out of scope for now.

## 3. Tasks

The ordered work is the build plan. The issue numbers, in that order:

0. Import Wiki Ticket SDD at `5964d42`. No GitHub issue. Done when `tests/test_checkpoint.py` passes in this repository and `worklog --version` prints `0.24.14`.
1. [#40](https://github.com/SpillwaveSolutions/harness-handoff/issues/40), then close [#4](https://github.com/SpillwaveSolutions/harness-handoff/issues/4) when that story's tasks are done.
2. Resume here: [#6](https://github.com/SpillwaveSolutions/harness-handoff/issues/6), [#43](https://github.com/SpillwaveSolutions/harness-handoff/issues/43), [#44](https://github.com/SpillwaveSolutions/harness-handoff/issues/44), [#9](https://github.com/SpillwaveSolutions/harness-handoff/issues/9), [#49](https://github.com/SpillwaveSolutions/harness-handoff/issues/49), [#50](https://github.com/SpillwaveSolutions/harness-handoff/issues/50), [#7](https://github.com/SpillwaveSolutions/harness-handoff/issues/7), [#45](https://github.com/SpillwaveSolutions/harness-handoff/issues/45), [#46](https://github.com/SpillwaveSolutions/harness-handoff/issues/46), [#8](https://github.com/SpillwaveSolutions/harness-handoff/issues/8), [#47](https://github.com/SpillwaveSolutions/harness-handoff/issues/47), [#48](https://github.com/SpillwaveSolutions/harness-handoff/issues/48), [#29](https://github.com/SpillwaveSolutions/harness-handoff/issues/29), [#89](https://github.com/SpillwaveSolutions/harness-handoff/issues/89), [#90](https://github.com/SpillwaveSolutions/harness-handoff/issues/90).
3. Cold read: [#10](https://github.com/SpillwaveSolutions/harness-handoff/issues/10), [#51](https://github.com/SpillwaveSolutions/harness-handoff/issues/51), [#52](https://github.com/SpillwaveSolutions/harness-handoff/issues/52), [#11](https://github.com/SpillwaveSolutions/harness-handoff/issues/11), [#53](https://github.com/SpillwaveSolutions/harness-handoff/issues/53), [#54](https://github.com/SpillwaveSolutions/harness-handoff/issues/54).
4. Before acting: [#5](https://github.com/SpillwaveSolutions/harness-handoff/issues/5), [#41](https://github.com/SpillwaveSolutions/harness-handoff/issues/41), [#42](https://github.com/SpillwaveSolutions/harness-handoff/issues/42), [#30](https://github.com/SpillwaveSolutions/harness-handoff/issues/30), [#91](https://github.com/SpillwaveSolutions/harness-handoff/issues/91), [#92](https://github.com/SpillwaveSolutions/harness-handoff/issues/92), [#12](https://github.com/SpillwaveSolutions/harness-handoff/issues/12), [#55](https://github.com/SpillwaveSolutions/harness-handoff/issues/55), [#56](https://github.com/SpillwaveSolutions/harness-handoff/issues/56), [#13](https://github.com/SpillwaveSolutions/harness-handoff/issues/13), [#57](https://github.com/SpillwaveSolutions/harness-handoff/issues/57), [#58](https://github.com/SpillwaveSolutions/harness-handoff/issues/58).
5. Act or stop: [#14](https://github.com/SpillwaveSolutions/harness-handoff/issues/14), [#59](https://github.com/SpillwaveSolutions/harness-handoff/issues/59), [#60](https://github.com/SpillwaveSolutions/harness-handoff/issues/60), [#15](https://github.com/SpillwaveSolutions/harness-handoff/issues/15), [#61](https://github.com/SpillwaveSolutions/harness-handoff/issues/61), [#62](https://github.com/SpillwaveSolutions/harness-handoff/issues/62). Mark 60 and 62 done only when the imported tests already prove the refusal.
6. Draft tickets for FR-029, FR-030, and FR-032 before calling the REL-001 exit done. They are in the PRD and not in the ticket set. Do not open them as a side effect of documentation.
7. REL-001 exit fixtures. Close epic [#1](https://github.com/SpillwaveSolutions/harness-handoff/issues/1) only when that exit holds.
8. REL-002 after the exit, unless Q-016 moves a story. Issues 16, 63, 64, then 17 through 23 and 31 with their tasks.
9. REL-003. Issue 24 can start once handoffs are being recorded. Issues 25 through 28 stay only if Q-006 keeps the annotation loop.

## 4. Quality Strategy

The pull request that makes a ticket's acceptance true sets that ticket file to `status: done`, names the acceptance bullet in a test, and merges with a merge commit. After the merge, close the GitHub issue and point at the pull request. Close a parent story only when every task under it is done. Leave the epic open until the release exit holds.

Fixtures are [acceptance-fixtures.md](https://github.com/SpillwaveSolutions/harness-handoff/blob/main/docs/harness-handoff/tech-docs/acceptance-fixtures.md). REL-001 exit: at least 9 of 10 cold-start runs correct on each variant, and zero lost edits in 20 round-trip runs. D-004 (a real claim link) and D-005 (a fake tracker with lag and body edits) are not built by the first tasks. The exit note says the fixtures are not honest until those exist.

## 5. Risks

- `architecture.md` and `plans/harness-handoff-implementation.plan.md` still say code waits on Q-002. That wait is over. Leave the older plan's status fields as they are.
- FR-029, FR-030, and FR-032 can be skipped because they have no ticket files. The build plan puts them in named slices before the REL-001 exit.
- FR-005's acceptance is read-back. The standing default for Q-003 is to read the Resume here section back.
- Duplicate detection depends on D-005. The first tasks do not build that adapter.
- The imported compactor keeps the current state of an open item and drops intermediate changes. NFR-004 requires checkpoint history to survive. That gap is later work, not a change to make during the import.
