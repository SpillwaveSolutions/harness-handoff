---
doc: ../11-decision-rights.md
score: 88
blocking: 0
graded: 2026-12-12
grader: prd-adversary (prd-forge 0.14.0), pass after 0.4.0
---

# Why Decision rights scored 88

| Dimension | Score | Why |
| --- | --- | --- |
| Decision coverage | 3 | The resuming worker's own calls at ST-004 and ST-005 are still covered only through TR-007's conditions. ST-018 is on TR-014. |
| Approver | 3 | TR-017 and TR-018 still rest on the sponsor's general authority. |
| Delegation stance | 3 | Stated for every rule, including the never-delegated set. TR-010 still has the coordinator, an agent, accept another agent's proposal. The sponsor may override. |
| Evidence | 4 | TR-010, TR-011 and the annotation proposal each require "the agent's reasons" and "the limits of what it could see". |
| Escalation | 4 | TR-009: "If the coordinator is unavailable, the change waits." TR-010: "If the coordinator is unavailable, the conflict stays open; nothing is chosen by combine order." |
| Testability | 3 | TR-017 and TR-018 now refuse an agent that accepts, declines or republishes. TR-015 still tests a feature more than a right. |
| No design | 4 | No model, threshold or agent design. |
| Reversal | 4 | TR-009: "The sponsor sees every change and every reversal in the sync report". TR-011: "the sponsor sees the collapse in the sync report and may reopen the closed duplicate." |

## Blocking defects

None.

## How to raise the grade

- **Decision coverage, approver, delegation, testability:** the leftovers in the table. Delegation stays at 3 while an agent confirms another agent's proposal; that is the coordinator's role, and the sponsor's view is the reversal.

## Notes

Round after 0.4.0. Earlier: 63 with 6 blocking, then 78.
