---
doc: ../prd.md
score: null
blocking: 0
graded: 2026-12-12
grader: prd-domain-voice (prd-forge 0.14.0), pass after 0.4.0
---

# Domain voice

DOMAIN: multi-agent software delivery and work tracking

CITATIONS
WCAG 2.2, W3C Recommendation, current version 12 December 2024, first published 5 October 2023: verified. W3C publication history lists Recommendation on 5 October 2023 and again on 12 December 2024 (https://www.w3.org/standards/history/WCAG22/ and https://www.w3.org/TR/WCAG22/). Success criteria 1.3.1, 1.3.2, 1.3.3 and 1.4.1 are criteria in that Recommendation. WCAG2ICT is the W3C group's note for applying WCAG to non-web content; this pass did not re-open the note's text, so the "applied to plain-text reports through WCAG2ICT" clause is verified as a real document and unverified as to the exact mapping.
MoSCoW, Given/When/Then, and the worklog spec step 8: carried from the earlier pass; not re-fetched. No new regulation number was added in 0.4.0.

TERMS USED WRONGLY
1. "merge order" in O-002 and P-002 is the audit's phrase for what this set now calls combine order. Kept as a quotation of the 2026-12-11 audit. The glossary's combine order says it is not a git merge.
2. NFR-002 "Branches merged at once" uses merge for the parallel-work scale target. The source sentence then says the 20 is a ceiling above 11 named actors. A reader can take "merged" as git. The journeys say combine.

TERMS OF ART THAT MATCH
compaction, sync, checkpoint, claim, gate, handoff marker `<!-- handoff` / `<!-- review-handoff`, archive, snapshot, Ready label. Session-end check is defined and matches FR-032.

GENERIC WHERE THE DOMAIN IS PRECISE
None new. "Note" on the wiki pages was counted as the freeze document, not a reader annotation, and the spike says so.

GLOSSARY GAPS IN ACCEPTANCE CRITERIA
"locally", "proposed change", and "review" used as a gate are still not glossary entries. "session-end check" and "combine order" are.

NOTES
No client facts were put into the web query. The query was the standard name and the date only.
