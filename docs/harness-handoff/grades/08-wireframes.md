---
doc: ../08-wireframes.md
score: 97
blocking: 0
graded: 2026-12-12
grader: prd-adversary (prd-forge 0.14.0), pass after 0.4.0
---

# Why Wireframes scored 97

| Dimension | Score | Why |
| --- | --- | --- |
| Coverage | 4 | WF-010 draws the blocked Resume here for FR-012. WF-002 illustrates FR-029, WF-003 illustrates FR-030, WF-004 illustrates FR-031, WF-012 illustrates FR-032. |
| Traceability | 3 | WF-003 (PER-002, ST-002) still lists FR-018, whose stage is ST-010. WF-011 is the ST-010 state that SC-008 uses. |
| The person's view | 4 | WF-002's claim line is "holder (link)". WF-003's duplicates line has a link on each ticket. |
| Real content | 4 | Real names, revisions and ticket numbers throughout. |
| Marks explained | 4 | prd-validate: every sketch's marks run 1 to n and match the drawing. |
| No design | 4 | No colours, fonts, platform or vendor. |
| States | 4 | WF-007 shows "Moved: N-004 lost its paragraph". WF-008 is empty. WF-009 is baseline red. WF-010 is blocked. |
| Every control earns its place | 4 | Reports only. |

## Blocking defects

None.

## How to raise the grade

- **Traceability (3 to 4):** take FR-018 off WF-003 and leave it on WF-011.

## Notes

Drawings were not rendered. Marks were checked by prd-validate against the Salt files.
