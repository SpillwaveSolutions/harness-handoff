---
doc: ../08-functional-requirements.md
score: 84
blocking: 0
graded: 2026-12-12
grader: prd-adversary (prd-forge 0.14.0), pass after 0.4.0
---

# Why Functional requirements scored 84

| Dimension | Score | Why |
| --- | --- | --- |
| Test 1 - named user | 3 | FR-014 and FR-005 still name a user who neither acts nor sees the outcome. |
| Test 2 - visible outcome | 3 | FR-002, FR-008 and FR-027 now say what the resuming worker sees. FR-023 is still a behaviour claim. |
| Test 3 - acceptance | 3 | FR-001's last criterion is pass-or-fail for the three refusals, and it says "the question of required parts stays open." FR-022 still leaves the note's fate open. |
| Test 4 - priority | 4 | 17 must and 15 should. The musts on the release line include FR-029, FR-030 and FR-032. prd-validate reports no mismatch. |
| Test 5 - no technology | 3 | "PR #5", "a race" and storage-shaped words remain in criteria. |
| Atomicity | 3 | FR-009 is gates and claim. FR-029 is the permitted verdict. FR-017 is the open item. FR-031 is the closed item. FR-026 chooses the text. FR-030 keeps the other text. FR-014 and FR-010 still join more than one capability. |
| Traceability | 4 | Every requirement has a stage and an objective that exist. |
| Coverage | 4 | Every release-line stage has a must. FR-029, FR-030, FR-031 and FR-032 each have a wireframe. |

## Blocking defects

None.

## How to raise the grade

- **Test 3 (3 to 4):** waiting on Rick for which checkpoint parts are required (FR-001). Until then the three refusals are the test.
- **Test 1, Test 2, Test 5, Atomicity:** the leftovers named above. Not Rick's, except FR-001's parts.

## Notes

17 must, 15 should, counted from the front matter after 0.4.0.
