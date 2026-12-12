---
doc: ../12-assumptions-risks-dependencies.md
score: 100
blocking: 0
graded: 2026-12-12
grader: prd-adversary (prd-forge 0.14.0), pass after 0.4.0
---

# Why Assumptions, risks and dependencies scored 100

| Dimension | Score | Why |
| --- | --- | --- |
| Assumptions surfaced | 4 | Includes the uncomfortable ones: workers read the checkpoint first (A-001) and a 15-line checkpoint is enough (A-005). |
| if_false | 4 | Each names the section or id that would change. |
| Risk scoring | 4 | R-001 is high/high, mitigation_by is 2027-02-28, and the mitigation names FR-032: "when a session ends, every ticket still in progress that the session changed must show a checkpoint recorded in that session, or the ticket shows 'no checkpoint' and the coordinator is told." |
| Risk ownership | 4 | One named role per risk. |
| Dependency status | 4 | Status, date and blocks per dependency; D-001 to D-003 delivered on 2026-12-12. |
| Timing | 4 | Every dependency dated before the release line. |

## Blocking defects

None.

## How to raise the grade

Nothing in the rubric is short of 4. The owner line still says "proposed; Q-001", which the ownership dimension already scores as one named role.

## Notes

The session-end check is FR-032. It is no longer only a sentence in the mitigation.
