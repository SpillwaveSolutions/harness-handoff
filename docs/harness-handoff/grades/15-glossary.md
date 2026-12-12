---
doc: ../15-glossary.md
score: 85
blocking: 0
graded: 2026-12-12
grader: prd-adversary (prd-forge 0.14.0), pass after 0.4.0
---

# Why Glossary scored 85

| Dimension | Score | Why |
| --- | --- | --- |
| Coverage | 2 | Session-end check and combine order are defined. "locally", "proposed change" and "review" as a gate are still missing. |
| Author's voice | 4 | Definitions use the board's own words. |
| Disambiguation | 4 | `not` on the commonly confused terms, including combine order versus a git merge. |
| Consistency | 3 | Journeys, FR-015 and PER-004 say "combine" for parallel work and "merge" for branches. O-002 and P-002 still quote the audit's "merge orders". |
| Authority | 4 | MoSCoW, Given/When/Then, spike and workflow stage cite their sources, with departures stated. |

## Blocking defects

None.

## How to raise the grade

- **Coverage (2 to 4):** add locally, proposed change, and review-as-a-gate.
- **Consistency (3 to 4):** when the audit quotation is paraphrased, say combine order, and keep "merge orders" only inside the quotation.

## Notes

"merge" remains the word for git branches and for the authority line "may not approve, merge, release".
