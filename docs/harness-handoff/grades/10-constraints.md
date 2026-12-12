---
doc: ../10-constraints.md
score: 95
blocking: 0
graded: 2026-12-12
grader: prd-adversary (prd-forge 0.14.0), pass after 0.4.0
---

# Why Constraints scored 95

| Dimension | Score | Why |
| --- | --- | --- |
| Named authority | 3 | C-001 now quotes the Ready label ("Rick only: this work ticket may be claimed") and two sentences from issue 430. That is a board instruction, not a regulation clause. |
| Non-negotiable | 4 | Each is imposed from outside the product. |
| Verification | 4 | Each has a runnable check. C-004 cites the worklog spec's step 8 and that checkpoints in the ticket's history stay readable (FR-007). |
| Linkage | 4 | C-004 applies to FR-007, FR-017 and FR-031 and names NFR-004. C-001 applies to FR-010 and FR-020 and names NFR-010. |
| Separation | 4 | No constraint is written as a requirement. |

## Blocking defects

None.

## How to raise the grade

- **Named authority (3 to 4):** a regulation or written policy citation for C-001 beyond the board ticket, if one exists. Issue 430 is the authority this set has.

## Notes

C-004's settlement matches compaction: the current snapshot and the closed item's last snapshot stay; folded-away event lines need not.
