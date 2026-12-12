---
doc: ../06-scenarios.md
score: 89
blocking: 0
graded: 2026-12-12
grader: prd-adversary (prd-forge 0.14.0), pass after 0.4.0
---

# Why Scenarios scored 89

| Dimension | Score | Why |
| --- | --- | --- |
| Concreteness | 3 | SC-003 and SC-006 still leave the dependency and the original title thin. |
| Bound to a journey | 4 | Every id resolves. SC-011 is J-004 at ST-017 only. SC-014 is J-001 at ST-005. |
| One goal | 3 | SC-011 now only republishes. SC-012 still ends on a fork the reader must choose. |
| Variant coverage | 4 | J-004 has one happy path (SC-011) and two exceptions (SC-012, SC-016). prd-validate no longer warns on the ratio. |
| Outcome testability | 3 | SC-002 never names who can clear the blocker. SC-012 does not test its last step. |
| User's view | 3 | SC-008's context still says "the tracker's search lags 5 seconds" rather than only what the coordinator sees. |
| First use, return and concurrency | 4 | SC-014 starts from checkpoint state "none". Return and concurrent cases were already present. |
| Lifecycle | 4 | LC-001's close transition says "TR-013 is the sponsor's approval of a parent close and does not apply to this transition." SC-015 ends with the checkpoint state closed. |
| Priority | 4 | Every must sits on the release line. |

## Blocking defects

None.

## How to raise the grade

- **Concreteness, one goal, outcome testability, user's view:** the leftovers in the table. Not waiting on Rick.
- SC-016 is a written exception for "the sponsor has not named this release as meaningful." Rick has not narrated that case.

## Notes

SC-008's wireframe is WF-011 at ST-010, so the sync report at ST-002 is no longer pulled across journeys.
