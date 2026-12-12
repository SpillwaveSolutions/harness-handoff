---
doc: ../13-open-questions.md
score: 96
blocking: 0
graded: 2026-12-12
grader: prd-adversary (prd-forge 0.14.0), pass after 0.4.0
---

# Why Open questions scored 96

| Dimension | Score | Why |
| --- | --- | --- |
| Decider | 4 | Every question names Richard Hightower, sponsor. Q-001 asks him to confirm that. |
| Date | 4 | Each date falls before what it blocks. |
| Blocks | 4 | Every blocked id exists. |
| Answerability | 4 | Decision questions now carry an option line and "Not chosen." Q-001: "the sponsor approves and owns every objective, or a named second person approves". Measured questions point at section 3. |
| Honesty | 4 | Every hedge in sections 1 to 11 has a question, including Q-016 and Q-017. |
| Hygiene | 3 | Q-009, Q-010 and Q-014 have results in the spike and no `answer` field. They stay open because Rick has not accepted the measurements. |

## Blocking defects

None.

## How to raise the grade

- **Hygiene (3 to 4):** when Rick accepts a measurement, set `answer` and record it in the change log. Do not set `answer` before he does.

## Notes

Q-017's spike states both freshness options and does not pick the limit.
