---
name: Harness Handoff through PRD Forge
overview: >-
  Take the Harness Handoff PRD (draft 0.3.0, docs/harness-handoff/, built by hand from the
  prd-forge v0.14.0 skill) from draft to approved and then to a buildable release 1.
  The set validates (18 documents, 0 errors, 3 warnings). Every section is at least 70 with
  0 blocking defects, except the change log at 67, which waits on Rick's approval (Q-001).
  The engineer reviewer's verdict is "buildable with gaps". PRs #456, #457 and #458 in
  wiki_ticket_sdd merged on 2026-12-12 (D-001 to D-003 delivered). Same-field
  last-write-wins, sync body overwrite and non-atomic create stay in scope as FR-014/FR-015,
  FR-005/FR-026 and FR-018. This plan supersedes nothing; harness-handoff-plan.md is unchanged.
cursor:
  subagentId: "bc-14323d3c-6d9e-5fe6-8b60-23e93dd107d6"
todos:
  - id: decide-approver
    content: "Rick answers Q-001 by 2027-01-08: who approves the PRD, and whether he decides every other open question and owns each objective, risk and assumption."
    status: pending
  - id: decide-scope-questions
    content: "Rick answers the scope and ownership questions by their dates: Q-002 fork or upstream, Q-003 who owns ticket text (read back and check, or push-only), Q-005 close evidence, Q-007 claim reconcile (all 2027-01-15); Q-004 retention, Q-016 whether any of J-002 moves into release 1, Q-017 offline staleness (2027-01-31); Q-006 wiki loop release (2027-03-31)."
    status: pending
  - id: score-satisfaction
    content: "Rick scores every stage of J-001, J-002 and J-003 from 1 to 5 (Q-012, by 2027-01-31). Add a pain and a need for each stage scored 1 or 2, then regrade section 5."
    status: pending
  - id: run-baseline-spikes
    content: "Run the baseline spikes and write their results into sections 3 and 9: Q-008 cold-start share, Q-009 duplicate-ticket race, Q-010 closure evidence (2027-02-15), Q-011 tracker round-trip (2027-01-31), Q-013 lost wiki annotations (2027-04-30), Q-014 handoff frequency (2027-01-31) and Q-015 team count (2027-03-31)."
    status: completed
  - id: close-engineer-gaps
    content: "Close the engineer reviewer's remaining gaps: name the offline source for claim and gates (follows Q-017); add criteria to the trust rules that have no requirement; settle how the ticket's history survives compaction (C-004, FR-007); define the session-end checkpoint check that R-001's mitigation relies on."
    status: completed
  - id: raise-grades
    content: "Apply each grades/<file>.md 'How to raise the grade' list: split FR-009, FR-017 and FR-026; define FR-001's required checkpoint parts (Rick); draw a blocked WF-001 and the moved-note WF-007; split J-003; fix SC-008 and SC-010's wireframe stages (validator warnings); use 'combine' consistently. Then rerun the three graders (prd-adversary, engineer, domain voice) and prd-validate."
    status: completed
  - id: write-adrs
    content: "Write ADRs for the three bugs kept in scope: field-level conflict detection when folding the log (FR-014, FR-015); a body round trip that reads the Resume here section back before a sync overwrites it (FR-005, FR-026, Q-003); idempotent ticket create, with duplicates reported and collapsed (FR-018, TR-009)."
    status: completed
  - id: render-and-export
    content: "Once mmdc, plantuml and uv with python-docx are installed, render diagrams/WF-001 to WF-009.puml and the journey diagrams, and export the set to Word and PDF. Both were skipped in this run because the tools are missing."
    status: completed
  - id: circulate-review
    content: "Move the set from draft to review: all sections at least 70, 0 blocking, validator clean, approver named. Circulate it to the personas' representatives and record comments in section 16."
    status: pending
  - id: record-approval
    content: "Rick records the approval (name, role, date, decision, conditions) in 16-change-log.md, which clears the validator's 'no approver' warning and raises the change log above 70."
    status: pending
  - id: build-rel-001
    content: "Build REL-001 'Safe handoff' (J-001 ST-001 to ST-006, FR-001 to FR-012, FR-026 and FR-027; target 2027-03-31). File the work in the worklog of the repo it lands in (upstream or fork, per Q-002), and merge only when every gate is green."
    status: pending
---

# Harness Handoff through PRD Forge

The PRD set is at `docs/harness-handoff/` in this store: `prd.md`, sections 01 to 16,
`08-wireframes.md`, `diagrams/WF-001.puml` to `WF-009.puml`, and one `grades/<file>.md` per document.

Release line: REL-001 is J-001 (ST-001 to ST-006), target 2027-03-31. REL-002 covers parallel
safety (J-002, FR-013 to FR-020 and FR-028), target 2027-06-30. REL-003 covers sponsor steering
and the wiki loop (FR-021 to FR-025), target 2027-09-30. All dates are indicative.
