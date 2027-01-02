# Harness Handoff tickets

These pages are a record of the plan. [GitHub Issues](https://github.com/SpillwaveSolutions/harness-handoff/issues) shows the current state of each ticket. The `status` in each page was last matched to GitHub on 2027-01-02.

Drafted from PRD 0.3.0 (draft) and [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430).
Every feature story traces one functional requirement. Tasks trace the same requirement through their parent story.
Epics are sub-issues of planning-board #430. Stories are sub-issues of an epic. Tasks are sub-issues of a story.

101 tickets. Each `issue_url` is the GitHub issue.

| Level | ID | Title | Milestone | Kind | Parent | Issue |
| --- | --- | --- | --- | --- | --- | --- |
| epic | HH-E-001 | Safe handoff | REL-001 | feature |  | [#1](https://github.com/SpillwaveSolutions/harness-handoff/issues/1) |
| epic | HH-E-002 | Safe parallel updates | REL-002 | feature |  | [#2](https://github.com/SpillwaveSolutions/harness-handoff/issues/2) |
| epic | HH-E-003 | Sponsor steering | REL-003 | feature |  | [#3](https://github.com/SpillwaveSolutions/harness-handoff/issues/3) |
| story | HH-S-001 | Record a checkpoint on the ticket | REL-001 | feature | HH-E-001 | [#4](https://github.com/SpillwaveSolutions/harness-handoff/issues/4) |
| story | HH-S-002 | See each piece of evidence marked current or stale for the ticket's current revision | REL-001 | feature | HH-E-001 | [#5](https://github.com/SpillwaveSolutions/harness-handoff/issues/5) |
| story | HH-S-003 | Sync the checkpoint to the tracker ticket as a Resume here section that people can read | REL-001 | feature | HH-E-001 | [#6](https://github.com/SpillwaveSolutions/harness-handoff/issues/6) |
| story | HH-S-004 | See a conflict, with both texts and their authors, when the Resume here section changed on both sides | REL-001 | feature | HH-E-001 | [#7](https://github.com/SpillwaveSolutions/harness-handoff/issues/7) |
| story | HH-S-005 | Have a correction made to the Resume here section in the tracker kept, so the next worker reads it | REL-001 | feature | HH-E-001 | [#8](https://github.com/SpillwaveSolutions/harness-handoff/issues/8) |
| story | HH-S-006 | Read, in every sync report, each tracker field about to be replaced, with its old and new value | REL-001 | feature | HH-E-001 | [#9](https://github.com/SpillwaveSolutions/harness-handoff/issues/9) |
| story | HH-S-007 | Open a ticket in a fresh session and read its checkpoint with no transcript | REL-001 | feature | HH-E-001 | [#10](https://github.com/SpillwaveSolutions/harness-handoff/issues/10) |
| story | HH-S-008 | Re-run the recorded smoke check at the recorded baseline revision and see whether the baseline is green or red | REL-001 | feature | HH-E-001 | [#11](https://github.com/SpillwaveSolutions/harness-handoff/issues/11) |
| story | HH-S-009 | See each pending gate and any claim mismatch, with a link, before acting | REL-001 | feature | HH-E-001 | [#12](https://github.com/SpillwaveSolutions/harness-handoff/issues/12) |
| story | HH-S-010 | See every verdict and approval with the revision it covers | REL-001 | feature | HH-E-001 | [#13](https://github.com/SpillwaveSolutions/harness-handoff/issues/13) |
| story | HH-S-011 | Record a new checkpoint after a permitted action, keeping the earlier one in the ticket's history | REL-001 | feature | HH-E-001 | [#14](https://github.com/SpillwaveSolutions/harness-handoff/issues/14) |
| story | HH-S-012 | Stop at a blocker by recording it, its link, and who can clear it | REL-001 | feature | HH-E-001 | [#15](https://github.com/SpillwaveSolutions/harness-handoff/issues/15) |
| story | HH-S-013 | Delegate subtasks under a parent, each with its own holder and its own checkpoint | REL-002 | feature | HH-E-002 | [#16](https://github.com/SpillwaveSolutions/harness-handoff/issues/16) |
| story | HH-S-014 | Change different fields of the same item in parallel and have every change kept | REL-002 | feature | HH-E-002 | [#17](https://github.com/SpillwaveSolutions/harness-handoff/issues/17) |
| story | HH-S-015 | See a conflict whenever parallel work gives one field two different values | REL-002 | feature | HH-E-002 | [#18](https://github.com/SpillwaveSolutions/harness-handoff/issues/18) |
| story | HH-S-016 | Resolve a same-field conflict by choosing a value and recording who chose it and why | REL-002 | feature | HH-E-002 | [#19](https://github.com/SpillwaveSolutions/harness-handoff/issues/19) |
| story | HH-S-017 | Have a late change reach an open item, or come back as a decision if the item has closed | REL-002 | feature | HH-E-002 | [#20](https://github.com/SpillwaveSolutions/harness-handoff/issues/20) |
| story | HH-S-018 | Read, in the same sync run, any duplicate tracker ticket a race created | REL-002 | feature | HH-E-002 | [#21](https://github.com/SpillwaveSolutions/harness-handoff/issues/21) |
| story | HH-S-019 | See, for each subtask under review, the evidence for the revision named in the review request | REL-002 | feature | HH-E-002 | [#22](https://github.com/SpillwaveSolutions/harness-handoff/issues/22) |
| story | HH-S-020 | See, before approving a parent's close, each subtask's state, its verdict, and whether its evidence is current | REL-002 | feature | HH-E-002 | [#23](https://github.com/SpillwaveSolutions/harness-handoff/issues/23) |
| story | HH-S-021 | See recent activity across tickets for a chosen window, 14 days by default | REL-003 | feature | HH-E-003 | [#24](https://github.com/SpillwaveSolutions/harness-handoff/issues/24) |
| story | HH-S-022 | Leave a note on a published snapshot and receive an acknowledgement with an identifier | REL-003 | feature | HH-E-003 | [#25](https://github.com/SpillwaveSolutions/harness-handoff/issues/25) |
| story | HH-S-023 | Turn open annotations into a proposed change to the source document | REL-003 | feature | HH-E-003 | [#26](https://github.com/SpillwaveSolutions/harness-handoff/issues/26) |
| story | HH-S-024 | Accept or decline each part of a proposed change, giving a reason for each decline | REL-003 | feature | HH-E-003 | [#27](https://github.com/SpillwaveSolutions/harness-handoff/issues/27) |
| story | HH-S-025 | Read a republished snapshot that shows every annotation still unresolved | REL-003 | feature | HH-E-003 | [#28](https://github.com/SpillwaveSolutions/harness-handoff/issues/28) |
| story | HH-S-026 | Resolve a conflict on the Resume here section by choosing which text stands | REL-001 | feature | HH-E-001 | [#29](https://github.com/SpillwaveSolutions/harness-handoff/issues/29) |
| story | HH-S-027 | See whether each prerequisite of the ticket is done, including prerequisites closed long ago | REL-001 | feature | HH-E-001 | [#30](https://github.com/SpillwaveSolutions/harness-handoff/issues/30) |
| story | HH-S-029 | See whether the next action is permitted before acting | REL-001 | feature | HH-E-001 | [#157](https://github.com/SpillwaveSolutions/harness-handoff/issues/157) |
| story | HH-S-030 | Keep the Resume here text that was not chosen, as a note on the ticket | REL-001 | feature | HH-E-001 | [#158](https://github.com/SpillwaveSolutions/harness-handoff/issues/158) |
| story | HH-S-032 | Be asked, when a session ends, for a checkpoint on every in-progress ticket the session changed | REL-001 | feature | HH-E-001 | [#159](https://github.com/SpillwaveSolutions/harness-handoff/issues/159) |
| story | HH-S-028 | Have a parent's close refused while any subtask is open or rests on stale evidence | REL-002 | feature | HH-E-002 | [#31](https://github.com/SpillwaveSolutions/harness-handoff/issues/31) |
| story | HH-S-Q002 | Decide whether Harness Handoff is a fork or an upstream change | REL-001 | triage | HH-E-001 | [#32](https://github.com/SpillwaveSolutions/harness-handoff/issues/32) |
| story | HH-S-Q003 | Decide who owns the Resume here text in the tracker | REL-001 | triage | HH-E-001 | [#33](https://github.com/SpillwaveSolutions/harness-handoff/issues/33) |
| story | HH-S-Q004 | Decide how long a closed item's checkpoint stays in the local log | REL-001 | triage | HH-E-001 | [#34](https://github.com/SpillwaveSolutions/harness-handoff/issues/34) |
| story | HH-S-Q005 | Decide whether a close must cite evidence whenever the item has acceptance criteria | REL-002 | triage | HH-E-002 | [#35](https://github.com/SpillwaveSolutions/harness-handoff/issues/35) |
| story | HH-S-Q006 | Decide whether the wiki annotation loop is in release 3 | REL-003 | triage | HH-E-003 | [#36](https://github.com/SpillwaveSolutions/harness-handoff/issues/36) |
| story | HH-S-Q016 | Decide whether any parallel-safety work moves into release 1 | REL-001 | triage | HH-E-001 | [#37](https://github.com/SpillwaveSolutions/harness-handoff/issues/37) |
| story | HH-S-Q017 | Decide how stale a claim, a gate, and the current revision may be when resuming offline | REL-001 | triage | HH-E-001 | [#38](https://github.com/SpillwaveSolutions/harness-handoff/issues/38) |
| task | HH-T-001-1 | Validate and store a checkpoint | REL-001 | feature | HH-S-001 | [#39](https://github.com/SpillwaveSolutions/harness-handoff/issues/39) |
| task | HH-T-001-2 | Show the stored checkpoint on the ticket | REL-001 | feature | HH-S-001 | [#40](https://github.com/SpillwaveSolutions/harness-handoff/issues/40) |
| task | HH-T-002-1 | Mark evidence current or stale against the current revision | REL-001 | feature | HH-S-002 | [#41](https://github.com/SpillwaveSolutions/harness-handoff/issues/41) |
| task | HH-T-002-2 | Show an empty evidence list plainly | REL-001 | feature | HH-S-002 | [#42](https://github.com/SpillwaveSolutions/harness-handoff/issues/42) |
| task | HH-T-003-1 | Render the checkpoint as a delimited Resume here section | REL-001 | feature | HH-S-003 | [#43](https://github.com/SpillwaveSolutions/harness-handoff/issues/43) |
| task | HH-T-003-2 | Leave the local checkpoint alone when the tracker is unreachable | REL-001 | feature | HH-S-003 | [#44](https://github.com/SpillwaveSolutions/harness-handoff/issues/44) |
| task | HH-T-004-1 | Hash the Resume here block and open a both-sides conflict | REL-001 | feature | HH-S-004 | [#45](https://github.com/SpillwaveSolutions/harness-handoff/issues/45) |
| task | HH-T-004-2 | Push a worker-only change with no conflict | REL-001 | feature | HH-S-004 | [#46](https://github.com/SpillwaveSolutions/harness-handoff/issues/46) |
| task | HH-T-005-1 | Ingest a tracker-only correction of the next action | REL-001 | feature | HH-S-005 | [#47](https://github.com/SpillwaveSolutions/harness-handoff/issues/47) |
| task | HH-T-005-2 | Treat a missing Resume here section as a conflict | REL-001 | feature | HH-S-005 | [#48](https://github.com/SpillwaveSolutions/harness-handoff/issues/48) |
| task | HH-T-006-1 | Preview every field a sync would replace | REL-001 | feature | HH-S-006 | [#49](https://github.com/SpillwaveSolutions/harness-handoff/issues/49) |
| task | HH-T-006-2 | Say when a sync replaces nothing | REL-001 | feature | HH-S-006 | [#50](https://github.com/SpillwaveSolutions/harness-handoff/issues/50) |
| task | HH-T-007-1 | Read the latest checkpoint offline after compaction and a round trip | REL-001 | feature | HH-S-007 | [#51](https://github.com/SpillwaveSolutions/harness-handoff/issues/51) |
| task | HH-T-007-2 | Refuse to invent a next action when no checkpoint exists | REL-001 | feature | HH-S-007 | [#52](https://github.com/SpillwaveSolutions/harness-handoff/issues/52) |
| task | HH-T-008-1 | Re-run the recorded smoke check at the recorded revision | REL-001 | feature | HH-S-008 | [#53](https://github.com/SpillwaveSolutions/harness-handoff/issues/53) |
| task | HH-T-008-2 | Show baseline green or baseline red | REL-001 | feature | HH-S-008 | [#54](https://github.com/SpillwaveSolutions/harness-handoff/issues/54) |
| task | HH-T-009-1 | Show gates and a claim mismatch with their links | REL-001 | feature | HH-S-009 | [#55](https://github.com/SpillwaveSolutions/harness-handoff/issues/55) |
| task | HH-T-009-2 | Stamp claim and gates with the last sync time | REL-001 | feature | HH-S-009 | [#56](https://github.com/SpillwaveSolutions/harness-handoff/issues/56) |
| task | HH-T-010-1 | Bind each verdict and approval to one revision | REL-001 | feature | HH-S-010 | [#57](https://github.com/SpillwaveSolutions/harness-handoff/issues/57) |
| task | HH-T-010-2 | Show a revision-less verdict as covering nothing | REL-001 | feature | HH-S-010 | [#58](https://github.com/SpillwaveSolutions/harness-handoff/issues/58) |
| task | HH-T-011-1 | Append a checkpoint after a permitted action | REL-001 | feature | HH-S-011 | [#59](https://github.com/SpillwaveSolutions/harness-handoff/issues/59) |
| task | HH-T-011-2 | Refuse a next-action write from a worker who does not hold the claim | REL-001 | feature | HH-S-011 | [#60](https://github.com/SpillwaveSolutions/harness-handoff/issues/60) |
| task | HH-T-012-1 | Record a blocker without holding the claim | REL-001 | feature | HH-S-012 | [#61](https://github.com/SpillwaveSolutions/harness-handoff/issues/61) |
| task | HH-T-012-2 | Refuse a blocker that has no link | REL-001 | feature | HH-S-012 | [#62](https://github.com/SpillwaveSolutions/harness-handoff/issues/62) |
| task | HH-T-013-1 | Create subtasks that name a parent, a holder, and an empty checkpoint | REL-002 | feature | HH-S-013 | [#63](https://github.com/SpillwaveSolutions/harness-handoff/issues/63) |
| task | HH-T-013-2 | Refuse an unknown holder | REL-002 | feature | HH-S-013 | [#64](https://github.com/SpillwaveSolutions/harness-handoff/issues/64) |
| task | HH-T-014-1 | Keep distinct-field writes in either fold order | REL-002 | feature | HH-S-014 | [#65](https://github.com/SpillwaveSolutions/harness-handoff/issues/65) |
| task | HH-T-014-2 | Stop the combine when one worker's changes cannot be read | REL-002 | feature | HH-S-014 | [#66](https://github.com/SpillwaveSolutions/harness-handoff/issues/66) |
| task | HH-T-015-1 | Record a same-field conflict when two writes share a base and differ | REL-002 | feature | HH-S-015 | [#67](https://github.com/SpillwaveSolutions/harness-handoff/issues/67) |
| task | HH-T-015-2 | Skip the conflict when both workers wrote the same value | REL-002 | feature | HH-S-015 | [#68](https://github.com/SpillwaveSolutions/harness-handoff/issues/68) |
| task | HH-T-016-1 | Resolve a conflict with a value, a person, and a reason | REL-002 | feature | HH-S-016 | [#69](https://github.com/SpillwaveSolutions/harness-handoff/issues/69) |
| task | HH-T-016-2 | Refuse a resolution that has no reason | REL-002 | feature | HH-S-016 | [#70](https://github.com/SpillwaveSolutions/harness-handoff/issues/70) |
| task | HH-T-017-1 | Apply a late event onto an item that is still open | REL-002 | feature | HH-S-017 | [#71](https://github.com/SpillwaveSolutions/harness-handoff/issues/71) |
| task | HH-T-017-2 | Hold a late event for a closed item as a decision | REL-002 | feature | HH-S-017 | [#72](https://github.com/SpillwaveSolutions/harness-handoff/issues/72) |
| task | HH-T-018-1 | Report both tickets and a proposed survivor in the same run | REL-002 | feature | HH-S-018 | [#73](https://github.com/SpillwaveSolutions/harness-handoff/issues/73) |
| task | HH-T-018-2 | Say when duplicates could not be checked | REL-002 | feature | HH-S-018 | [#74](https://github.com/SpillwaveSolutions/harness-handoff/issues/74) |
| task | HH-T-019-1 | Show the reviewer evidence judged against the requested revision | REL-002 | feature | HH-S-019 | [#75](https://github.com/SpillwaveSolutions/harness-handoff/issues/75) |
| task | HH-T-019-2 | Name the revision when no evidence matches it | REL-002 | feature | HH-S-019 | [#76](https://github.com/SpillwaveSolutions/harness-handoff/issues/76) |
| task | HH-T-020-1 | Assemble the parent-close view | REL-002 | feature | HH-S-020 | [#77](https://github.com/SpillwaveSolutions/harness-handoff/issues/77) |
| task | HH-T-020-2 | Show a missing verdict as 'no verdict' | REL-002 | feature | HH-S-020 | [#78](https://github.com/SpillwaveSolutions/harness-handoff/issues/78) |
| task | HH-T-021-1 | Build a read-only activity view over existing events | REL-003 | feature | HH-S-021 | [#79](https://github.com/SpillwaveSolutions/harness-handoff/issues/79) |
| task | HH-T-021-2 | Show the empty window in words | REL-003 | feature | HH-S-021 | [#80](https://github.com/SpillwaveSolutions/harness-handoff/issues/80) |
| task | HH-T-022-1 | Acknowledge a note on a published snapshot with an identifier | REL-003 | feature | HH-S-022 | [#81](https://github.com/SpillwaveSolutions/harness-handoff/issues/81) |
| task | HH-T-022-2 | Point a note on a replaced snapshot at the newer one | REL-003 | feature | HH-S-022 | [#82](https://github.com/SpillwaveSolutions/harness-handoff/issues/82) |
| task | HH-T-023-1 | Propose a source change whose parts name their annotations | REL-003 | feature | HH-S-023 | [#83](https://github.com/SpillwaveSolutions/harness-handoff/issues/83) |
| task | HH-T-023-2 | Turn a note that needs a decision into an open question | REL-003 | feature | HH-S-023 | [#84](https://github.com/SpillwaveSolutions/harness-handoff/issues/84) |
| task | HH-T-024-1 | Record accept or decline per part | REL-003 | feature | HH-S-024 | [#85](https://github.com/SpillwaveSolutions/harness-handoff/issues/85) |
| task | HH-T-024-2 | Refuse a decline that has no reason | REL-003 | feature | HH-S-024 | [#86](https://github.com/SpillwaveSolutions/harness-handoff/issues/86) |
| task | HH-T-025-1 | Carry unresolved annotations onto the new snapshot | REL-003 | feature | HH-S-025 | [#87](https://github.com/SpillwaveSolutions/harness-handoff/issues/87) |
| task | HH-T-025-2 | List notes whose text moved | REL-003 | feature | HH-S-025 | [#88](https://github.com/SpillwaveSolutions/harness-handoff/issues/88) |
| task | HH-T-026-1 | Resolve a Resume here conflict without dropping either text | REL-001 | feature | HH-S-026 | [#89](https://github.com/SpillwaveSolutions/harness-handoff/issues/89) |
| task | HH-T-026-2 | Refuse a Resume here resolution that has no reason | REL-001 | feature | HH-S-026 | [#90](https://github.com/SpillwaveSolutions/harness-handoff/issues/90) |
| task | HH-T-027-1 | Resolve open, closed, and archived prerequisites | REL-001 | feature | HH-S-027 | [#91](https://github.com/SpillwaveSolutions/harness-handoff/issues/91) |
| task | HH-T-027-2 | Name the unfinished prerequisite and block the next action | REL-001 | feature | HH-S-027 | [#92](https://github.com/SpillwaveSolutions/harness-handoff/issues/92) |
| task | HH-T-032-1 | Name each in-progress ticket a session changed, and whether it has a checkpoint | REL-001 | feature | HH-S-032 | [#160](https://github.com/SpillwaveSolutions/harness-handoff/issues/160) |
| task | HH-T-032-2 | Mark the ticket and tell the next session when no checkpoint was recorded | REL-001 | feature | HH-S-032 | [#161](https://github.com/SpillwaveSolutions/harness-handoff/issues/161) |
| task | HH-T-028-1 | Refuse a parent close for an open or stale subtask | REL-002 | feature | HH-S-028 | [#93](https://github.com/SpillwaveSolutions/harness-handoff/issues/93) |
| task | HH-T-028-2 | Close the parent only with the sponsor's approval | REL-002 | feature | HH-S-028 | [#94](https://github.com/SpillwaveSolutions/harness-handoff/issues/94) |
| task | HH-T-Q002 | Record the decision for Q-002 | REL-001 | triage | HH-S-Q002 | [#95](https://github.com/SpillwaveSolutions/harness-handoff/issues/95) |
| task | HH-T-Q003 | Record the decision for Q-003 | REL-001 | triage | HH-S-Q003 | [#96](https://github.com/SpillwaveSolutions/harness-handoff/issues/96) |
| task | HH-T-Q004 | Record the decision for Q-004 | REL-001 | triage | HH-S-Q004 | [#97](https://github.com/SpillwaveSolutions/harness-handoff/issues/97) |
| task | HH-T-Q005 | Record the decision for Q-005 | REL-002 | triage | HH-S-Q005 | [#98](https://github.com/SpillwaveSolutions/harness-handoff/issues/98) |
| task | HH-T-Q006 | Record the decision for Q-006 | REL-003 | triage | HH-S-Q006 | [#99](https://github.com/SpillwaveSolutions/harness-handoff/issues/99) |
| task | HH-T-Q016 | Record the decision for Q-016 | REL-001 | triage | HH-S-Q016 | [#100](https://github.com/SpillwaveSolutions/harness-handoff/issues/100) |
| task | HH-T-Q017 | Record the decision for Q-017 | REL-001 | triage | HH-S-Q017 | [#101](https://github.com/SpillwaveSolutions/harness-handoff/issues/101) |

