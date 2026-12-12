---
doc: ../05-user-journeys.md
score: 81
blocking: 0
graded: 2026-12-12
grader: prd-adversary (prd-forge 0.14.0), pass after 0.4.0
---

# Why User journeys scored 81

| Dimension | Score | Why |
| --- | --- | --- |
| One goal | 4 | J-003's goal is recent activity only. J-004's goal is "Wiki feedback is answered, and no unresolved annotation is lost on a republish." |
| Ordered stages | 3 | J-002's review stage now says the holder closes the subtask before the parent close. J-004's review stage says an accepted part is applied. J-003 has 2 stages, under the rubric's 5 to 8. |
| Person per stage | 4 | Every stage names a persona actor. |
| Decision per stage | 4 | Every stage has a decision. ST-018's decision is on TR-014. |
| Stage acceptance | 3 | ST-008 still tests the coordinator's act; ST-010 is still easy to misread as a later run; ST-012 still has no actor for "closing is requested". |
| Inputs and outputs | 3 | ST-008's input still omits the parent; ST-017's input still omits unresolved annotations. |
| Handoffs | 4 | J-003 and J-004 name the next actor on each stage that changes hands, including "The coordinator, to republish". |
| No technology | 4 | No vendor, system or component named. |
| End state | 3 | J-003's end state is one condition. J-001's "no gate was passed" is still ambiguous. |
| Satisfaction | 0 | No stage is scored. Q-012 is still Rick's, and it now also covers J-004 and ST-018. |
| Golden thread | 3 | Exactly one (J-001). ST-003 is still optional by its own decision. |
| Steps outside the product | 4 | Tracker reader, reviewer and the smoke check are included. |

## Blocking defects

None.

## How to raise the grade

- **Satisfaction (0 to 4):** waiting on Rick (Q-012). Score every stage 1 to 5, including ST-018 and J-004, and add a pain and need for each 1 or 2.
- **Ordered stages (3 to 4):** J-003 is complete at two stages; lengthen it only if a step is actually missing.
- **Stage acceptance, inputs, end state, golden thread:** the leftovers named in the table. Not Rick's.

## Notes

Round after the J-003 split. Earlier rounds: 71, then 73 with a blocking defect fixed in 0.3.0.
