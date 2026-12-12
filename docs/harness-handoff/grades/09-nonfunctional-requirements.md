---
doc: ../09-nonfunctional-requirements.md
score: 93
blocking: 0
graded: 2026-12-12
grader: prd-adversary (prd-forge 0.14.0), pass after 0.4.0
---

# Why Non-functional requirements scored 93

| Dimension | Score | Why |
| --- | --- | --- |
| Numbers | 4 | Every target has a quantity. NFR-003's target is "100% of 40 runs". |
| Percentiles | 4 | NFR-001 uses p95 under a stated load. |
| Measurement | 4 | NFR-003 says "Run all 40 cold-start runs (SC-001 to SC-004, 10 each)" in "the release 1 pilot, 2027-03-31 through 2027-04-30." |
| Category coverage | 4 | All eight categories, localisation marked not applicable with a reason. |
| Derivation | 3 | NFR-001 and NFR-002 cite "11 distinct actors" on 2026-11-25 and "46.75 per week". The same sentences say concurrent workers were not measured, and "The target of 20 branches is a design ceiling above that day's 11 named actors". Q-008's spike now says four variants, matching NFR-010. |
| No technology | 3 | "449 closed-item lines" still names a storage shape. |
| Scope | 4 | applies_to on 9 of 10; every id exists. |

## Blocking defects

None.

## How to raise the grade

- **Derivation (3 to 4):** replace the 20-branch ceiling with a measured concurrency, or say the target is 11 named actors and stop calling 20 a measurement.
- **No technology (3 to 4):** say "about 450 closed items" without "lines".

## Notes

The pilot window is stated on NFR-003. NFR-006 and NFR-007 say "the pilot" and rely on that window.
