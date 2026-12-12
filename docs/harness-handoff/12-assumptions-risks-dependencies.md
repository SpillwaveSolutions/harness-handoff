---
id: harness-handoff-assumptions-risks-dependencies
kind: assumptions-risks-dependencies
schema: prd-forge/assumptions-risks-dependencies@1
title: Assumptions, risks and dependencies
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 11
order: 120
score: 100
blocking: 0
graded: 2026-12-12
assumptions:
  - id: A-001
    assumption: >-
      A resuming worker reads the ticket's checkpoint before acting.
    if_false: >-
      O-001 cannot be met; FR-007 would have to be enforced at session start, and section 10 would need a rule for it.
    validated_by: >-
      The cold-start fixture: record whether each run reads the checkpoint first.
    owner: Richard Hightower, sponsor (proposed; Q-001)
    category: usability
    evidence: some
    validate_by: 2027-02-28
  - id: A-002
    assumption: >-
      The trackers Rick uses let people edit a section of a ticket's text and let it be read back.
    if_false: FR-005 holds for GitHub Issues only; OUT-004 stays out of scope.
    validated_by: "Q-011's spike on Jira, Azure DevOps and Linear."
    owner: Richard Hightower, sponsor (proposed; Q-001)
    category: feasibility
    evidence: some
    validate_by: 2027-01-31
  - id: A-003
    assumption: >-
      Every ticket in progress can name a smoke check that a fresh worker can re-run offline.
    if_false: >-
      FR-008 becomes 'record that no smoke check exists', and O-001's target applies only to tickets that have one.
    validated_by: Count tickets in the pilot that name a runnable smoke check.
    owner: Richard Hightower, sponsor (proposed; Q-001)
    category: feasibility
    evidence: none
    validate_by: 2027-02-28
  - id: A-004
    assumption: >-
      The three upstream fixes, wiki_ticket_sdd PRs 456, 457 and 458, stay in place under release 1 work; all three merged on 2026-12-12.
    if_false: >-
      Releases 1 and 2 must carry the parent close guard, the archive fold and archived-prerequisite resolution itself; FR-017 and FR-020 grow.
    validated_by: >-
      The PRs' merge state: all three merged on 2026-12-12; re-check that their tests still pass when release 1 work starts.
    owner: Richard Hightower, sponsor (proposed; Q-001)
    category: viability
    evidence: strong
    validate_by: 2027-01-15
  - id: A-005
    assumption: >-
      A checkpoint short enough to read at a glance, at most 15 lines, carries enough to resume.
    if_false: >-
      The checkpoint grows into a second log, against the non-goals; section 6 must be revisited.
    validated_by: "The cold-start fixture's scores against checkpoint length."
    owner: Richard Hightower, sponsor (proposed; Q-001)
    category: usability
    evidence: none
    validate_by: 2027-02-28
risks:
  - id: R-001
    risk: >-
      Workers stop updating the checkpoint and it goes stale without anyone noticing.
    likelihood: high
    impact: high
    mitigation: >-
      FR-002 and FR-010 mark stale evidence and approvals automatically. FR-032 is the session-end check: when a session ends, every ticket still in progress that the session changed must show a checkpoint recorded in that session, or the ticket shows 'no checkpoint' and the coordinator is told.
    owner: Richard Hightower, sponsor (proposed; Q-001)
    trigger: >-
      More than 1 in 10 tickets in progress has a stale checkpoint at the daily review.
    response: reduce
    mitigation_by: 2027-02-28
    status: open
  - id: R-002
    risk: >-
      Conflict and overwrite reports become so frequent that people stop reading them.
    likelihood: medium
    impact: medium
    mitigation: >-
      Reports list only real disagreements (equal values raise no conflict, FR-015) and say 'no fields replaced' when nothing changed (FR-006).
    owner: Richard Hightower, sponsor (proposed; Q-001)
    trigger: More than 5 conflicts per day on the board.
    response: reduce
    mitigation_by: 2027-03-15
    status: open
  - id: R-003
    risk: "The tracker's search lag keeps producing duplicate tickets."
    likelihood: medium
    impact: high
    mitigation: >-
      FR-018 reports every duplicate in the same run, and the existing collapse repairs it; a guarantee is a non-goal.
    owner: Richard Hightower, sponsor (proposed; Q-001)
    trigger: Any unreported duplicate in the race fixture.
    response: reduce
    mitigation_by: 2027-03-15
    status: open
  - id: R-004
    risk: The fork drifts from upstream Wiki Ticket SDD and loses its fixes.
    likelihood: medium
    impact: medium
    mitigation: >-
      Q-002 decides fork or upstream before release 1; most changes here also fix upstream bugs.
    owner: Richard Hightower, sponsor (proposed; Q-001)
    trigger: An upstream fix that does not reach the fork within one release.
    response: avoid
    mitigation_by: 2027-01-15
    status: open
  - id: R-005
    risk: Workers read the checkpoint as an approval or a claim.
    likelihood: medium
    impact: high
    mitigation: >-
      FR-009 and FR-010 show claims, verdicts and approvals with their own records; TR-005 and TR-006 keep them out of the checkpoint's authority.
    owner: Richard Hightower, sponsor (proposed; Q-001)
    trigger: Any fixture run that treats a checkpoint as permission.
    response: reduce
    mitigation_by: 2027-02-28
    status: open
dependencies:
  - id: D-001
    need: Closing a parent is refused while any child is open.
    from: Wiki Ticket SDD maintainers, PR 456 (worklog close guard)
    status: delivered
    by: 2026-12-12
    owner: Richard Hightower, sponsor (proposed; Q-001)
    blocks: [ST-012]
  - id: D-002
    need: >-
      Nightly compaction runs green and folds the archive, so retention can be measured.
    from: Wiki Ticket SDD maintainers, PR 457 (compaction fix)
    status: delivered
    by: 2026-12-12
    owner: Richard Hightower, sponsor (proposed; Q-001)
    blocks: [ST-004, ST-009]
  - id: D-003
    need: The roadmap resolves prerequisites that moved to the archive.
    from: Wiki Ticket SDD maintainers, PR 458 (archived prerequisites)
    status: delivered
    by: 2026-12-12
    owner: Richard Hightower, sponsor (proposed; Q-001)
    blocks: [ST-005]
  - id: D-004
    need: >-
      The board's supported claim process, which the product links to and does not run (OUT-002).
    from: Planning board maintainers
    status: requested
    by: 2027-02-15
    owner: Richard Hightower, sponsor (proposed; Q-001)
    blocks: [ST-005]
  - id: D-005
    need: >-
      An offline test tracker that can simulate edits, search lag and concurrent sync runs.
    from: Wiki Ticket SDD maintainers (the existing fake tracker, to be extended)
    status: requested
    by: 2027-02-01
    owner: Richard Hightower, sponsor (proposed; Q-001)
    blocks: [ST-002, ST-010]
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-decision-rights, kind: decision-rights, path: ./11-decision-rights.md, title: "Decision rights and trust rules" }
  next: { id: harness-handoff-open-questions, kind: open-questions, path: ./13-open-questions.md, title: "Open questions" }
---

# Assumptions, risks and dependencies

Three dependencies are the upstream fixes, treated as landing. The highest risk is a checkpoint that goes stale unnoticed (R-001).

## Assumptions

| ID | Assumption | If false |
| --- | --- | --- |
| A-001 | A resuming worker reads the ticket's checkpoint before acting. | O-001 cannot be met; FR-007 would have to be enforced at session start, and section 10 would need a rule for it. |
| A-002 | The trackers Rick uses let people edit a section of a ticket's text and let it be read back. | FR-005 holds for GitHub Issues only; OUT-004 stays out of scope. |
| A-003 | Every ticket in progress can name a smoke check that a fresh worker can re-run offline. | FR-008 becomes 'record that no smoke check exists', and O-001's target applies only to tickets that have one. |
| A-004 | The three upstream fixes, wiki_ticket_sdd PRs 456, 457 and 458, stay in place under release 1 work; all three merged on 2026-12-12. | Releases 1 and 2 must carry the parent close guard, the archive fold and archived-prerequisite resolution itself; FR-017 and FR-020 grow. |
| A-005 | A checkpoint short enough to read at a glance, at most 15 lines, carries enough to resume. | The checkpoint grows into a second log, against the non-goals; section 6 must be revisited. |

## Risks

| ID | Risk | L | I | By |
| --- | --- | --- | --- | --- |
| R-001 | Workers stop updating the checkpoint and it goes stale without anyone noticing. | high | high | 2027-02-28 |
| R-002 | Conflict and overwrite reports become so frequent that people stop reading them. | medium | medium | 2027-03-15 |
| R-003 | The tracker's search lag keeps producing duplicate tickets. | medium | high | 2027-03-15 |
| R-004 | The fork drifts from upstream Wiki Ticket SDD and loses its fixes. | medium | medium | 2027-01-15 |
| R-005 | Workers read the checkpoint as an approval or a claim. | medium | high | 2027-02-28 |

## Dependencies

| ID | Need | From | Status | By |
| --- | --- | --- | --- | --- |
| D-001 | Closing a parent is refused while any child is open. | Wiki Ticket SDD maintainers, PR 456 (worklog close guard) | delivered | 2026-12-12 |
| D-002 | Nightly compaction runs green and folds the archive, so retention can be measured. | Wiki Ticket SDD maintainers, PR 457 (compaction fix) | delivered | 2026-12-12 |
| D-003 | The roadmap resolves prerequisites that moved to the archive. | Wiki Ticket SDD maintainers, PR 458 (archived prerequisites) | delivered | 2026-12-12 |
| D-004 | The board's supported claim process, which the product links to and does not run (OUT-002). | Planning board maintainers | requested | 2027-02-15 |
| D-005 | An offline test tracker that can simulate edits, search lag and concurrent sync runs. | Wiki Ticket SDD maintainers (the existing fake tracker, to be extended) | requested | 2027-02-01 |

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### Assumptions in detail

#### A-001

**Assumption:** A resuming worker reads the ticket's checkpoint before acting.

**If false:** O-001 cannot be met; FR-007 would have to be enforced at session start, and section 10 would need a rule for it.

**Validated by:** The cold-start fixture: record whether each run reads the checkpoint first.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Category:** usability

**Evidence:** some

**Validate by:** 2027-02-28

#### A-002

**Assumption:** The trackers Rick uses let people edit a section of a ticket's text and let it be read back.

**If false:** FR-005 holds for GitHub Issues only; OUT-004 stays out of scope.

**Validated by:** Q-011's spike on Jira, Azure DevOps and Linear.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Category:** feasibility

**Evidence:** some

**Validate by:** 2027-01-31

#### A-003

**Assumption:** Every ticket in progress can name a smoke check that a fresh worker can re-run offline.

**If false:** FR-008 becomes 'record that no smoke check exists', and O-001's target applies only to tickets that have one.

**Validated by:** Count tickets in the pilot that name a runnable smoke check.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Category:** feasibility

**Evidence:** none

**Validate by:** 2027-02-28

#### A-004

**Assumption:** The three upstream fixes, wiki_ticket_sdd PRs 456, 457 and 458, stay in place under release 1 work; all three merged on 2026-12-12.

**If false:** Releases 1 and 2 must carry the parent close guard, the archive fold and archived-prerequisite resolution itself; FR-017 and FR-020 grow.

**Validated by:** The PRs' merge state: all three merged on 2026-12-12; re-check that their tests still pass when release 1 work starts.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Category:** viability

**Evidence:** strong

**Validate by:** 2027-01-15

#### A-005

**Assumption:** A checkpoint short enough to read at a glance, at most 15 lines, carries enough to resume.

**If false:** The checkpoint grows into a second log, against the non-goals; section 6 must be revisited.

**Validated by:** The cold-start fixture's scores against checkpoint length.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Category:** usability

**Evidence:** none

**Validate by:** 2027-02-28

### Risks in detail

#### R-001

**Risk:** Workers stop updating the checkpoint and it goes stale without anyone noticing.

**Likelihood:** high

**Impact:** high

**Mitigation:** FR-002 and FR-010 mark stale evidence and approvals automatically. FR-032 is the session-end check: when a session ends, every ticket still in progress that the session changed must show a checkpoint recorded in that session, or the ticket shows 'no checkpoint' and the coordinator is told.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Trigger:** More than 1 in 10 tickets in progress has a stale checkpoint at the daily review.

**Response:** reduce

**Mitigation by:** 2027-02-28

**Status:** open

#### R-002

**Risk:** Conflict and overwrite reports become so frequent that people stop reading them.

**Likelihood:** medium

**Impact:** medium

**Mitigation:** Reports list only real disagreements (equal values raise no conflict, FR-015) and say 'no fields replaced' when nothing changed (FR-006).

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Trigger:** More than 5 conflicts per day on the board.

**Response:** reduce

**Mitigation by:** 2027-03-15

**Status:** open

#### R-003

**Risk:** The tracker's search lag keeps producing duplicate tickets.

**Likelihood:** medium

**Impact:** high

**Mitigation:** FR-018 reports every duplicate in the same run, and the existing collapse repairs it; a guarantee is a non-goal.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Trigger:** Any unreported duplicate in the race fixture.

**Response:** reduce

**Mitigation by:** 2027-03-15

**Status:** open

#### R-004

**Risk:** The fork drifts from upstream Wiki Ticket SDD and loses its fixes.

**Likelihood:** medium

**Impact:** medium

**Mitigation:** Q-002 decides fork or upstream before release 1; most changes here also fix upstream bugs.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Trigger:** An upstream fix that does not reach the fork within one release.

**Response:** avoid

**Mitigation by:** 2027-01-15

**Status:** open

#### R-005

**Risk:** Workers read the checkpoint as an approval or a claim.

**Likelihood:** medium

**Impact:** high

**Mitigation:** FR-009 and FR-010 show claims, verdicts and approvals with their own records; TR-005 and TR-006 keep them out of the checkpoint's authority.

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Trigger:** Any fixture run that treats a checkpoint as permission.

**Response:** reduce

**Mitigation by:** 2027-02-28

**Status:** open

### Dependencies in detail

#### D-001

**Need:** Closing a parent is refused while any child is open.

**From:** Wiki Ticket SDD maintainers, PR 456 (worklog close guard)

**Status:** delivered

**By:** 2026-12-12

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Blocks:** ST-012

#### D-002

**Need:** Nightly compaction runs green and folds the archive, so retention can be measured.

**From:** Wiki Ticket SDD maintainers, PR 457 (compaction fix)

**Status:** delivered

**By:** 2026-12-12

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Blocks:** ST-004, ST-009

#### D-003

**Need:** The roadmap resolves prerequisites that moved to the archive.

**From:** Wiki Ticket SDD maintainers, PR 458 (archived prerequisites)

**Status:** delivered

**By:** 2026-12-12

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Blocks:** ST-005

#### D-004

**Need:** The board's supported claim process, which the product links to and does not run (OUT-002).

**From:** Planning board maintainers

**Status:** requested

**By:** 2027-02-15

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Blocks:** ST-005

#### D-005

**Need:** An offline test tracker that can simulate edits, search lag and concurrent sync runs.

**From:** Wiki Ticket SDD maintainers (the existing fake tracker, to be extended)

**Status:** requested

**By:** 2027-02-01

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Blocks:** ST-002, ST-010

<!-- /prd-forge:details -->
