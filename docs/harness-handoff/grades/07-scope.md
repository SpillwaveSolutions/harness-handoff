---
doc: ../07-scope.md
score: 92
blocking: 0
graded: 2026-12-12
grader: prd-adversary (prd-forge 0.14.0), pass after 0.4.0
---

# Why Scope scored 92

| Dimension | Score | Why |
| --- | --- | --- |
| Release line | 4 | J-001 ST-001 to ST-006, which the validator confirms completes the golden thread. |
| Completeness of value | 4 | A resuming worker reaches J-001's end state in release 1. |
| In-scope traceability | 4 | IN-001 to IN-006 each name a stage and requirement ids, now including FR-032, FR-030 and FR-029. |
| Out of scope | 4 | OUT-001 to OUT-005 each carry a revisit condition. OUT-001 names FR-031. OUT-005 names J-003 and J-004. |
| Non-goals | 4 | Covers what readers will assume, each with a reason. |
| Honesty | 2 | Parallel safety stays in release 2, and "Q-016 asks whether any of it must move into release 1" is still open. |

## Blocking defects

None.

## How to raise the grade

- **Honesty (2 to 4):** waiting on Rick (Q-016). Confirm the deferral, or pull FR-014, FR-015 and FR-018 into release 1.

## Notes

Unchanged score. The new requirement ids are traced; the deferral is still his.
