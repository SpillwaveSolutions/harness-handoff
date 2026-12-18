---
id: harness-handoff-change-log
kind: change-log
schema: prd-forge/change-log@1
title: Change log and approvals
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 15
order: 160
score: 67
blocking: 0
graded: 2026-12-12
changes:
  - version: "0.1.0"
    date: 2026-12-12
    title: First draft from planning-board issue 430
    author: >-
      Draft author: Grok Build worker bc-14323d3c, following prd-forge 0.14.0 by hand
    summary: >-
      Whole set drafted from issue 430, its eight comments, the handoff ticket audit and the earlier plan. Rick's decisions are open questions Q-001 to Q-016; no approver is named yet. Release 1 is the golden thread (handoff and resume); release 2 is parallel safety; release 3 is sponsor steering. The three upstream fixes (wiki_ticket_sdd PRs 456, 457, 458) are treated as landing (D-001 to D-003). The one-way body publish is handled in release 1; same-field last-write-wins and the non-atomic create in release 2.
    sections:
      - 1
      - 2
      - 3
      - 4
      - 5
      - 6
      - 7
      - 8
      - 9
      - 10
      - 11
      - 12
      - 13
      - 14
      - 15
  - version: "0.2.0"
    date: 2026-12-12
    title: Fixes from the first grading round
    author: >-
      Draft author: Grok Build worker bc-14323d3c, following prd-forge 0.14.0 by hand
    summary: >-
      Fixed every blocking defect the adversary found in sections 7, 8 and 10 and the engineer review's four cannot-build gaps: FR-026 resolves a Resume here conflict in release 1; FR-027 checks prerequisites; 'next permitted action' has one definition; verdicts are separated from the sponsor's approvals; never-delegated decisions now belong to the sponsor; FR-017 rewritten without storage terms; the parent close split into FR-020 and FR-028; WF-008 and WF-009 added for empty and red states. Vocabulary now matches Wiki Ticket SDD: compaction, not trim; sync, not publish, for the tracker. PRs 456, 457 and 458 merged on 2026-12-12, so D-001 to D-003 are delivered.
    sections:
      - 1
      - 2
      - 4
      - 5
      - 6
      - 7
      - 8
      - 9
      - 10
      - 11
      - 12
      - 14
      - 15
  - version: "0.3.0"
    date: 2026-12-12
    title: Fixes from the second grading round
    author: >-
      Draft author: Grok Build worker bc-14323d3c, following prd-forge 0.14.0 by hand
    summary: >-
      Cleared the remaining blocking defects: J-002 stages and FR-015 no longer assume branches; FR-005 and FR-007 no longer name storage or compaction; FR-011 and FR-012 agree that only the claim holder records a next action and any worker may record a blocker. A sync now brings back the claim, gates and newest revision, shown with their time (FR-009, NFR-003); how stale they may be is Q-017. Added handoffs and both-outcome acceptance to journey stages, and glossary entries for terms used in acceptance criteria. FR-001 now names the checkpoint instead of listing its fields; FR-014's outcome is what the coordinator is told after combining.
    sections:
      - 4
      - 5
      - 7
      - 8
      - 10
      - 12
      - 14
      - 15
  - version: "0.4.0"
    date: 2026-12-12
    title: Baselines, engineer gaps, and the third grading pass
    author: >-
      Draft author: Grok Build worker bc-c5fa3f50, following prd-forge 0.14.0
    summary: >-
      Recorded the 2026-12-12 spike results for Q-008 through Q-015 in section 3 and in the NFR sources. Q-008, Q-011, Q-013's loss count and Q-015 stay unmeasured. Settled checkpoint history under compaction (FR-007, C-004), named the session-end check (FR-032), and left Q-017's freshness limit unchosen. Split requirements and J-003, and added the blocked Resume here state. Which checkpoint parts are required, the approver, satisfaction scores, named teams, and whether FR-014, FR-015 and FR-018 move into release 1 still wait on Rick.
    sections:
      - 1
      - 3
      - 4
      - 5
      - 6
      - 7
      - 8
      - 9
      - 10
      - 11
      - 12
      - 13
      - 14
      - 15
  - version: "0.4.1"
    date: 2026-12-17
    title: Workflow import resolution on the checkpoint
    author: >-
      Claude, for Rick (harness-handoff PR 164)
    summary: >-
      Added FR-033 (release 1, must): a checkpoint records the version or digest each workflow import resolved to and the gates that applied, and evidence recorded for one resolution does not cover another. This was the one point from planning-board 430's 2026-12-15 comment not yet in the PRD; filed as harness-handoff 156. Rick chose to add this entry and to keep the next action not permitted on drift (2026-12-17).
    sections:
      - 8
      - 14
      - 15
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-glossary, kind: glossary, path: ./15-glossary.md, title: "Glossary" }
  next: null
---

# Change log and approvals

## 0.4.1 — 2026-12-17

Added FR-033 (release 1, must): a checkpoint records the version or digest each workflow import resolved to and the gates that applied, and evidence recorded for one resolution does not cover another. This was the one point from planning-board 430's 2026-12-15 comment not yet in the PRD; filed as harness-handoff 156. Rick chose to add this entry and to keep the next action not permitted on drift (2026-12-17).

## 0.4.0 — 2026-12-12

Recorded the 2026-12-12 spike results for Q-008 through Q-015 in section 3 and in the NFR sources. Q-008, Q-011, Q-013's loss count and Q-015 stay unmeasured. Settled checkpoint history under compaction (FR-007, C-004), named the session-end check (FR-032), and left Q-017's freshness limit unchosen. Split requirements and J-003, and added the blocked Resume here state. Which checkpoint parts are required, the approver, satisfaction scores, named teams, and whether FR-014, FR-015 and FR-018 move into release 1 still wait on Rick.

No approval is recorded: the approver is open question Q-001.

## 0.3.0 — 2026-12-12

Cleared the remaining blocking defects: J-002 stages and FR-015 no longer assume branches; FR-005 and FR-007 no longer name storage or compaction; FR-011 and FR-012 agree that only the claim holder records a next action and any worker may record a blocker. A sync now brings back the claim, gates and newest revision, shown with their time (FR-009, NFR-003); how stale they may be is Q-017. Added handoffs and both-outcome acceptance to journey stages, and glossary entries for terms used in acceptance criteria. FR-001 now names the checkpoint instead of listing its fields; FR-014's outcome is what the coordinator is told after combining.

## 0.2.0 — 2026-12-12

Fixed every blocking defect the adversary found in sections 7, 8 and 10 and the engineer review's four cannot-build gaps: FR-026 resolves a Resume here conflict in release 1; FR-027 checks prerequisites; 'next permitted action' has one definition; verdicts are separated from the sponsor's approvals; never-delegated decisions now belong to the sponsor; FR-017 rewritten without storage terms; the parent close split into FR-020 and FR-028; WF-008 and WF-009 added for empty and red states. Vocabulary now matches Wiki Ticket SDD: compaction, not trim; sync, not publish, for the tracker. PRs 456, 457 and 458 merged on 2026-12-12, so D-001 to D-003 are delivered.

## 0.1.0 — 2026-12-12

Whole set drafted from issue 430, its eight comments, the handoff ticket audit and the earlier plan. Rick's decisions are open questions Q-001 to Q-016; no approver is named yet. Release 1 is the golden thread (handoff and resume); release 2 is parallel safety; release 3 is sponsor steering. The three upstream fixes (wiki_ticket_sdd PRs 456, 457, 458) are treated as landing (D-001 to D-003). The one-way body publish is handled in release 1; same-field last-write-wins and the non-atomic create in release 2.

No approval is recorded: the approver is open question Q-001.

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### 0.1.0

**Summary:** Whole set drafted from issue 430, its eight comments, the handoff ticket audit and the earlier plan. Rick's decisions are open questions Q-001 to Q-016; no approver is named yet. Release 1 is the golden thread (handoff and resume); release 2 is parallel safety; release 3 is sponsor steering. The three upstream fixes (wiki_ticket_sdd PRs 456, 457, 458) are treated as landing (D-001 to D-003). The one-way body publish is handled in release 1; same-field last-write-wins and the non-atomic create in release 2.

**Date:** 2026-12-12

**Title:** First draft from planning-board issue 430

**Author:** Draft author: Grok Build worker bc-14323d3c, following prd-forge 0.14.0 by hand

**Sections:** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15

### 0.2.0

**Summary:** Fixed every blocking defect the adversary found in sections 7, 8 and 10 and the engineer review's four cannot-build gaps: FR-026 resolves a Resume here conflict in release 1; FR-027 checks prerequisites; 'next permitted action' has one definition; verdicts are separated from the sponsor's approvals; never-delegated decisions now belong to the sponsor; FR-017 rewritten without storage terms; the parent close split into FR-020 and FR-028; WF-008 and WF-009 added for empty and red states. Vocabulary now matches Wiki Ticket SDD: compaction, not trim; sync, not publish, for the tracker. PRs 456, 457 and 458 merged on 2026-12-12, so D-001 to D-003 are delivered.

**Date:** 2026-12-12

**Title:** Fixes from the first grading round

**Author:** Draft author: Grok Build worker bc-14323d3c, following prd-forge 0.14.0 by hand

**Sections:** 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15

### 0.3.0

**Summary:** Cleared the remaining blocking defects: J-002 stages and FR-015 no longer assume branches; FR-005 and FR-007 no longer name storage or compaction; FR-011 and FR-012 agree that only the claim holder records a next action and any worker may record a blocker. A sync now brings back the claim, gates and newest revision, shown with their time (FR-009, NFR-003); how stale they may be is Q-017. Added handoffs and both-outcome acceptance to journey stages, and glossary entries for terms used in acceptance criteria. FR-001 now names the checkpoint instead of listing its fields; FR-014's outcome is what the coordinator is told after combining.

**Date:** 2026-12-12

**Title:** Fixes from the second grading round

**Author:** Draft author: Grok Build worker bc-14323d3c, following prd-forge 0.14.0 by hand

**Sections:** 4, 5, 7, 8, 10, 12, 14, 15

### 0.4.0

**Summary:** Recorded the 2026-12-12 spike results for Q-008 through Q-015 in section 3 and in the NFR sources. Q-008, Q-011, Q-013's loss count and Q-015 stay unmeasured. Settled checkpoint history under compaction (FR-007, C-004), named the session-end check (FR-032), and left Q-017's freshness limit unchosen. Split requirements and J-003, and added the blocked Resume here state. Which checkpoint parts are required, the approver, satisfaction scores, named teams, and whether FR-014, FR-015 and FR-018 move into release 1 still wait on Rick.

**Date:** 2026-12-12

**Title:** Baselines, engineer gaps, and the third grading pass

**Author:** Draft author: Grok Build worker bc-c5fa3f50, following prd-forge 0.14.0

**Sections:** 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15

### 0.4.1

**Summary:** Added FR-033 (release 1, must): a checkpoint records the version or digest each workflow import resolved to and the gates that applied, and evidence recorded for one resolution does not cover another. This was the one point from planning-board 430's 2026-12-15 comment not yet in the PRD; filed as harness-handoff 156. Rick chose to add this entry and to keep the next action not permitted on drift (2026-12-17).

**Date:** 2026-12-17

**Title:** Workflow import resolution on the checkpoint

**Author:** Claude, for Rick (harness-handoff PR 164)

**Sections:** 8, 14, 15

<!-- /prd-forge:details -->
