# Changelog

## 0.25.2 — unreleased

- **A compaction commit no longer touches the roadmap (#201).** Every line compaction writes now carries the provenance of the log it folded (`prov_ev`, `prov_git`), the roadmap and IA manifest stamp `generated_at` and `git_hash` from that provenance, and the roadmap folds `archive.jsonl` too, so neither the per-merge compaction nor an eviction moves `docs/roadmap.md`. With `ticketing.sync_owner: ci`, per-merge ticket sync still writes link events, which are real changes and move the roadmap in the compaction PR; with the default `human`, as in this repo, the roadmap changes only on demand and at release. The first compaction of a log written before this change still re-renders once, because its old compact lines count as themselves.
- **Compaction guard and workflow fixes (tech council review of #194 and PR #219).** The compaction loop guard reads the merged PR's branch from the GitHub API instead of the merge commit's message (F5), in a new `bin/wiki-ticket/compact_guard.py` that does not compact, with a warning, when the API fails or answers with anything but a list of PRs (ticket sync still runs); a push compacts only when `triggers.pr-merge` lists `compact`, while per-merge ticket sync runs either way, and `worklog init` says so for an older config (F10); this repo's derived-docs workflow is now `derived-docs.yml` with the `chore/derived-docs-` branch prefix and `worklog-derived-docs` concurrency group, the same as the plugin template (F11, F12); compaction closes only its own PRs, so it never closes a release's roadmap PR; only a run that compacts closes the open compaction PR, and a merged PR with no usable branch name or an unreadable config skips compaction with a warning instead of stopping ticket sync (tech council round 3).

- **checkpoint.py is split into model, words, and tracker modules (#183).** `checkpoint_model`, `checkpoint_words` and `checkpoint_tracker` sit behind a re-exporting `checkpoint` facade, with no behavior change. worklog and sync_dispatch use the public `checkpoint.latest` and `checkpoint.SECRET` instead of private names (`checkpoint._latest` stays as a deprecated alias through 0.25.2). The plugin's init and uninstall install and remove the new modules.

- **Who wrote the tracker text, and who the sponsor is (#180, #181, #182).** `.work/config.yml` names the sponsors under `handoff.sponsors` (this repo: `RichardHightower`, `rick`; matching ignores case). The tracker side of a Resume here conflict shows the editor the tracker reports; the block's own who line is shown only as `(unverified)` (#180). Only a configured sponsor's tracker-verified text stands over the worker's in `worklog resolve`; any other tracker editor's text is a conflict the worker may resolve either way, the other side kept as a note (#181). An approval is named the sponsor's only when its author is a configured sponsor; otherwise `show` says `not the sponsor`. With no sponsors configured, nobody is the sponsor (#182). An approval also needs a sponsor to have recorded the row, so a worker typing a sponsor's name in `--verdict-by` reads as unverified; a conflict is the sponsor's only when the tracker reported its editor (`remote_verified`), so conflicts from before this change are unverified; the bare `tracker` fallback is never a sponsor; an unreadable config reads as no sponsors (tech council review of PR #205).

## 0.25.1 — 2026-12-21

Fixes from the review of the 0.25.0 handoff work, the first safe-parallel-update stories (delegate, combine conflicts, late changes), and what harness-handoff needed to replace Wiki Ticket on other projects: the port of its compaction commit fix and a plugin published from this repository.

- **`worklog delegate` creates subtasks with their own holder and an empty checkpoint (HH-S-013, #16).** `worklog delegate PARENT --title T --holder H` (repeat in pairs) writes one child per pair, one level below the parent, inheriting its kind, milestone and priority. Each child names the parent, its holder (as owner, so only the holder may record a next action), and an empty checkpoint, which reads "no checkpoint: ask the coordinator". A holder not in `handoff.workers` in `.work/config.yml`, or, when that is not set, not a worker the log has seen, is refused with "unknown holder: NAME" and nothing is written. The product records the holder the coordinator names and never picks one (TR-008).

- **A failing evidence row blocks the next action (#145).** `worklog show` said `Next action: permitted` when an evidence row at the current revision had failed, because the gate compared revisions and never read the result. A row now counts only when its result is `green`, `pass`, `passed`, `ok`, or `success`.

- **Revisions are shown by their first 8 characters (#146).** The pre-action words no longer special-case the acceptance example SHAs. Any full revision is shown as its first 8 characters; the Revision line still carries the full SHA.

- **`worklog keep-next` needs the claim and names the editor (#147).** A tracker correction of the next action by someone other than the claim holder is refused with "claim held by". `--edited-by` is required and recorded on the checkpoint with `edited_via: tracker`. Sync passes the name the block shows, marked `(unverified)`, or `tracker` when there is none, until the adapter can report the tracker's own edit history (US-041).

- **The claim match follows from the identities (#149).** `--claim-match` may be omitted; it is computed from holder and reader, and a flag that contradicts them is refused. `--claim-reader` must be the actor writing the checkpoint. `worklog show --require-permitted` exits 2 when the next action is not permitted, so a hook or agent loop can stop on it. A next-action write that follows a not-permitted read is now refused (below).

- **The gate refuses a next action that follows a not-permitted read (#149).** Rick's decision: when the latest checkpoint's read says the next action is not permitted, `worklog checkpoint --next-action` is refused with "the gate says not permitted: record a blocker, or pass --override-gate with a reason", and nothing is written. A blocker is still recorded. The first checkpoint on an item, and an older checkpoint with no pre-action facts and no unfinished `depends_on`, are not gated. `--override-gate REASON` records the action anyway and logs `gate_override` (who, when, why) on the record; `worklog show` names it. An override that was not needed is not logged.

- **`worklog show` gives one verdict, counting `depends_on` (#152).** When the checkpoint has pre-action facts, an unfinished `depends_on` prerequisite in the log makes the single verdict `not permitted`. The separate `dependency-ready` sentence appears only when the checkpoint has no pre-action facts.

- **A Resume here resolution is reported once (#151).** Sync used to print every resolution ever recorded on every run. It now prints each one on the first sync after it is recorded and keeps a hash of it in `.work/sync-state.json`.

- **A session end asks for a checkpoint (FR-032, #159).** `worklog session-check` names each ticket still in progress that the session changed, and whether the session recorded a checkpoint on it; it exits 1 when any has none. The SessionEnd hook runs it with `--record`, which marks each ticket without one: `worklog show` then leads with `no checkpoint` and the session end that left it, and the next SessionStart doctor names it. The next checkpoint clears the mark. FR-029 and FR-030, already built, are filed as #157 and #158.

- **Tracker text comes only from the item's own linked ticket (US-041, #118).** A pull used to ingest title, text, status and a close from any issue whose body carried an item's marker. Now a ticket that is not the item's linked ticket (the log's link, else this clone's last push) is named in the sync report, "ticket N carries the marker of X, whose linked ticket is M; nothing ingested from N", and nothing from it reaches the log. An ingested change records the tracker account that made it: adapters may report `edited_by` on a pull line (GitHub: the issue body's last editor, else its author, through one GraphQL call per 50 issues), and `worklog ingest --edited-by` makes it the event's actor. A kept tracker next action names that account instead of the "(unverified)" name from the block; the block name stays the fallback when the adapter cannot say.

- **A checkpoint records what a workflow import resolved to (#156).** `worklog checkpoint` takes `--factory-spec`, `--factory-revision` and `--factory-stage`, plus `--factory-import NAME=RESOLVED` for the version or digest each imported worker or blueprint resolved to and `--factory-gate` for each gate that applied. Both are optional; a checkpoint without them is unchanged. On resume, `worklog show --factory-import NAME=RESOLVED` names what the import resolves to now. A different resolution says "evidence and verdicts recorded for A do not cover B", and the next action is not permitted. No Open Factory Spec runtime is involved (OUT-003).

- **Compaction runs on every merge; the roadmap regenerates on demand and at release (#190).** `worklog-compact` now also runs on every push to `main` (nightly and manual runs stay, since eviction is age-based), and skips the merge of its own bot PR. `worklog-post-merge` became `worklog-derived-docs`: it runs on `workflow_dispatch` and when a release is published, not after every merged PR, and posts `sync --report` on the run summary. CI-owned ticket sync moved into the compaction run so tickets still close per merge. Trigger defaults are now `pr-merge: [compact, ticket-sync:close]`, and `release` starts with `roadmap-render`. `worklog init` installs `worklog-compact.yml` and `worklog-derived-docs.yml` on GitHub origins and prints a reminder to add the `WORKLOG_BOT_PAT` secret; uninstall removes them. The compaction commit still re-renders `docs/roadmap.md`, because the roadmap records the log's newest sha.

- **Parallel writes of one field are a conflict, not a silent win (HH-S-014, HH-S-015, HH-S-016; #17, #18, #19).** `worklog update` now records, per field, the write it replaced (`base`), as the proposed ADR HH-001 describes. Two writes of one field with the same base and different values apply neither: the item keeps the value from before, and the conflict lists every value with its author and time. The same value written twice is not a conflict, and distinct fields both survive. `worklog combine [NAME=]FILE...` brings workers' logs together, names each change and who made it, and exits 1 on a new conflict; a worker whose log cannot be read stops it with nothing written. `worklog resolve --field F --value V --reason R` chooses the value; no reason is refused with "give a reason". Writes with no base, including every event already in a log, and an update racing a close or reopen stay last-writer-wins.

- **A late change reaches an open item, or waits as a decision on a closed one (HH-S-017, US-040; #20, #117).** `worklog combine` re-issues a change that sorts below its item's compaction, with its author, when the item is still open. When the item has closed since, including one moved to the archive, the change is held as a `late` decision instead of being applied or dropped; `worklog resolve --field late:EV --reason R [--apply]` decides it. `compact.py --merge-check` now counts the archive's snapshots, so a late line for an archived item is reported instead of silently folded away, and `merge-rescue` holds such a change rather than re-applying it onto the closed item.

- **ADR-0012 records the Q-002 decision (#150),** and `13-open-questions.md` marks Q-002 to Q-006 and Q-017 decided (#153).

Further review findings (#166 to #179):

- **One revision rule for checkpoint and smoke (#169).** Both accept a full 40 or 64 character hex SHA in either case; smoke lowercases it before comparing with git. `smoke` keeps its own `handoff.checks` reader, now pinned by tests against fixed output and a YAML parser (#170).

- **`worklog smoke` has a time limit and says why a check failed (#171).** 600 seconds by default, or `handoff.timeout` / `handoff.timeouts.<name>`. A timed-out check is red with `Timed out`; a failing check prints its exit code and the last 20 lines of output.

- **`worklog smoke --record` writes the observed baseline (#172).** `worklog show` says whether the baseline came from smoke or was typed by hand.

- **No always-empty fields (#173).** Evidence rows no longer write an empty `link`, and gate rows write a `revision` only when one is given. Older records still read.

- **Claim and blocker links must be https (#174).** An `http://` link is refused with words that name https.

- **The secret refusal names what matched (#175)** (the keyword, or the token kind) and how to reword, without echoing the value.

- **A gate can be recorded as passed (#176).** `--gate-state passed --gate-revision <sha>`, once per gate. `show` lists passed gates. A pending gate, or one passed at another revision, keeps the next action not permitted.

- **Read-back follows an adapter capability (#177).** Adapters declare `resume_here_readback`; sync no longer branches on the tracker's name. Tests pin read-back to one batched tracker read per sync (#179).

- **A Resume here resolution is safe to retry (#178).** The checkpoint, sync state, and closing update are written in that order, and a retry after a failure writes no duplicates.

- **The plugin's copies are generated (#184).** `python3 bin/wiki-ticket/plugin_sync.py` writes `plugin/scripts/`, `plugin/hooks/scripts/` and `.claude/skills/` from their sources, and `--check` fails CI on a missing or hand-edited copy. It is the one list of mirrored files; `tests/test_plugin.py` reads it. Edit the source, then run it.

- **Bot compaction commits pass the commit-message check (#187).** Ported from Wiki Ticket after the import. `hooks/commit-msg` accepts a commit with no ULID or ticket only when `worklog-bot` authored it and every path is a work log or a file under `docs/`. CI calls it as `commit-msg --commit <sha>` so the decision reads the commit, not its subject line.

- **The plugin is published from harness-handoff (#188).** Every manifest (Claude Code, Codex, Cursor, Grok), `worklog --version` and the skill frontmatter say 0.25.1, and the homepage, repository and Codex marketplace line point at harness-handoff instead of wiki_ticket_sdd. The plugin keeps its name, `worklog@worklog-marketplace`, so a machine moving from Wiki Ticket removes that marketplace before adding this one.

- **Hygiene.** `.work/config.yml` points ticketing and the wiki at harness-handoff (#166). The post-merge job also regenerates the harness roadmap and documents its `WORKLOG_BOT_PAT` need (#167). Generated reading copies are marked `linguist-generated` (#168).

## 0.25.0 — 2026-12-13

- **`worklog checkpoint` records a blocker without holding the claim.** The ticket status becomes `blocked`. The command and `worklog show` name the status, the blocker text, its link, and who can clear it. A blocker with no link is still refused with "link the authoritative record" and the status stays as it was. The claim holder is not changed.

- **`worklog show` names a claim mismatch and each pending gate before the worker acts.** A claim held under another identity says `claim mismatch`, both identities, and the link to the claim record. A pending gate says `gate pending: {name}` and its link. Claim and gates carry `as of` the time they were last brought back, with no maximum age. The next action is `permitted` only when the baseline is green, every evidence row is current, every prerequisite is done, no gate is pending, and the claim matches. Otherwise it is `not permitted`. The read does not change who holds the claim. Flags: `--claim-holder`, `--claim-reader`, `--claim-match`, `--claim-link`, `--claim-as-of`, `--gate-name`, `--gate-link`, `--gate-as-of`, `--prereq-id`, `--prereq-state`, and `--prereq-link`.

- **`worklog show` names each verdict and approval with the revision it covers.** A passing verdict on an older revision says `verdict at` that revision and that the current revision is `not reviewed`. The sponsor's approval of the current revision says `approved by the sponsor at` that revision. A verdict with no revision says `verdict: revision unknown` and covers nothing. A verdict is never shown as the sponsor's approval. Rows are recorded with `--verdict-kind`, `--verdict-by`, `--verdict-result`, and `--verdict-revision`. A checkpoint with no verdicts keeps the words it already had.

- **`worklog show` names each prerequisite.** A prerequisite whose status is done, including one closed 30 days ago and later moved to the archive, is named done, and the next action is `dependency-ready` when every prerequisite is done. An unfinished prerequisite is `waiting on` that item with its link, and the next action is `not permitted`. A ticket with no prerequisites keeps the checkpoint words it already had.

- **`worklog show` marks each evidence row current or stale.** The mark compares the row's revision with the checkpoint's current revision. A match is current. Anything else is stale. The words name the check, the result, the revision, and the mark. A checkpoint with no evidence rows says `no evidence for this revision` and does not invent a result. Rows are recorded with `--evidence-check`, `--evidence-result`, and `--evidence-revision`.

- **`worklog smoke` re-runs the recorded smoke check at the baseline revision.** The checkpoint names the check. The command that runs is the argv `.work/config.yml` defines under `handoff.checks`, in a detached worktree at that revision. The worktree is removed when the run finishes. A pass prints `baseline green` and the revision. A failure prints `baseline red: stop new work` and the failing check. An unknown name is refused, and the checkpoint text is never executed as a shell command. A revision that is not already in this clone is refused without fetching. `worklog show` does not run the check.

- **`worklog show` reads the latest checkpoint offline.** A checkpoint written 20 days ago is shown unchanged after a tracker round trip and compaction. `worklog show` does not start the adapter.

- **A permitted next action appends a checkpoint and keeps the earlier one.** The ticket shows the new checkpoint. Compaction leaves the earlier checkpoint in history. A next-action write without the claim is refused with "claim held by" and says a blocker may be recorded instead.

- **A finished epic stays on the roadmap.** An epic whose members are all done stays in its section as N of N done, with an empty item table. Safe handoff on the harness roadmap reads 44 of 44 done.

## 0.24.14 — 2026-12-13

- **`worklog checkpoint` validates and appends a checkpoint.** One next action or one blocker, a full artifact link and revision, and a baseline revision with its smoke check. Two next actions are refused with "name one next action or one blocker", a bare number such as "PR #5" with "give the full link", and a credential with "remove the secret". A refusal writes nothing. The fold appends the record to `checkpoint_history` with the time and the worker. The record has no transcript field. A blocker with no link is refused with "link the authoritative record". A next action by someone other than the claim holder is refused with "claim held by {holder}".

- **`doc-verify` reads citation roots from config, and warns when it matches nothing.** `doc_verify.citation_roots` in `.work/config.yml` replaces the default folder list (`bin`, `tests`, `hooks`, `plugin`, `schema`, `docs`, `adapters`). With no setting, top-level directories git tracks are added to that default, so a repo whose code is in `src/` or `e2e/` is actually checked. A document that has a code fence or a `file:line` and still matches 0 citations is reported as `UNCITED`. That warning does not fail `--strict`. The banner `wiki-plan` publishes on a live page no longer contains an em dash.

- **`worklog close` refuses a parent with open children.** Closing (done or cancelled) an item whose children, or deeper descendants, are still `todo`, `in_progress`, or `blocked` exits non-zero, writes nothing, and lists each open descendant with its id, status, and title. `--force` closes it anyway; the children stay open and keep their parent link. `sync` passes `--force` when it mirrors a ticket the tracker already closed, so a remote close never turns into permanent drift.

- **The roadmap resolves archived prerequisites.** `render_roadmap` read only `todo.jsonl` and `done.jsonl`, so a `depends_on` target that retention had moved into `archive.jsonl` was listed as a bare id in "Blocked by", counted as blocked, and pushed a P2 item from Next to Later. Blockers now resolve against `todo + done + archive` folded together, so a shipped or cancelled prerequisite no longer blocks and a reopen after archival still does. Rows, counts, and `source_hash` still come from `todo + done` only. An id that resolves nowhere renders as `<id8> (missing)`.

## 0.24.13 — 2026-11-10

- **Installed scripts live in `bin/wiki-ticket/`, not `bin/`.** `worklog init` copies the CLI there, so a repo that already uses `bin/` for its own tools no longer picks up `fold.py`, `ulid.py`, `ia.py`, and the rest as siblings or as `PATH` commands. The command is `bin/wiki-ticket/worklog`. Re-run `/worklog:init` to upgrade: it re-copies the scripts and removes a `bin/<name>` left from 0.24.12 only when that file is still the stock script. A `bin/` file the repo owns is left alone, and `bin/` is removed only when nothing else is in it. `worklog uninstall` removes `bin/wiki-ticket/` and those same stock leftovers.


## 0.24.12 — 2026-09-19

- **CI can own ticket sync (#413).** `ticketing.sync_owner: ci` makes `worklog-post-merge` the syncer: it names the adapter (`WORKLOG_TICKET_ADAPTER`, since a runner cannot discover it), caches `.work/sync-state.json`, runs `worklog sync --push-only --force` with the bot token before rendering, and stages `.work/todo.jsonl` with the docs so the link events ride the derived-docs PR. A manual push sync in a CI-owned repo exits 1 without `--force`; `--report`, `--explain`, and `--pull-only` stay open; `session-doctor` notes the ownership. `ticketing.ci_dedupe_check: true` adds `worklog dedupe --dry-run --check` to every PR run (new `--check`: exit 1 on an agreed duplicate group), skipped when the token is absent. New helper `sync_dispatch.ticketing_config()`. This repository stays `sync_owner: human`.

- **Bot PRs use a maintainer PAT; the status bridge is gone (ADR-0011).** `worklog-compact` and `worklog-post-merge` open and merge their PRs with the `WORKLOG_BOT_PAT` secret (fine-grained, contents + pull-requests + issues read/write, one-year expiry; secret created 2026-09-19 with a one-year expiry, so rotate before 2026-09-19 of next year). `pull_request` and `push` checks now run natively on bot commits, so `plugin/scripts/associate-pr-checks.sh`, the `workflow_dispatch` wait, `actions: write`, `statuses: write`, and the `workflow_run` listener in `worklog-invariants` are deleted. Both bot workflows declare `permissions: contents: read` and fail at their first step when the secret is missing. Under the strict up-to-date policy a second open bot PR goes stale the moment the first merges, so each bot job closes every open `chore/compact-*` and `chore/post-merge-*` PR before regenerating from `main` (supersede, not rebase), and merges with `--delete-branch`. Post-merge skips its own PRs by branch prefix, which with a real identity is required rather than accidental. The `sync --report` step is no longer masked by `continue-on-error`; a drift finding reaches the PR comment, and a repo with no adapter gets no comment at all. An eviction-only compaction is titled `compact: evict to archive` instead of repeating last night's watermark.

This closes the plan `docs/plans/2026-09-19-review-v0-24-10-and-open-tickets.md` (epic #414): every workstream from the v0.24.10 review and issues #412 and #413 is merged. Live design docs regenerate after the tag through the design-docs skill in release mode; the freshness gate blocks the next release if that PR does not land.

## 0.24.11 — 2026-09-19

- **Release gate for design-doc freshness.** `doc-verify --strict` (repo-wide runs only, never the `--staged` hook) now reports `STALE` and fails when a live design doc's `git_hash` does not descend from the latest tag or when that tag has no freeze record in `docs/designs/` (either `<date>_<tag>-release.md` or the historical dated pair). Seven releases (v0.24.4 to v0.24.10) shipped with the live pair stamped at v0.24.3 because the regeneration step was prose. The release skill now spells out the `Agent` call and a completion check, and the live pair plus a freeze note for v0.24.10 land with this change.

- **`worklog init` writes `azure-pipelines.yml` for an Azure DevOps origin (#413).** Forge is detected from the origin remote (`dev.azure.com`, `*.visualstudio.com`); every other host keeps the GitHub Actions file. Same hook-only steps, existing file never overwritten, `uninstall` removes it. A contract test keeps the two templates' commands identical. The user guide gains a "CI wiring" section with the GitHub Actions to Azure Pipelines mapping table. Adapter and CI host are separate axes; no renderer, no forge override key.

- **Merge gate: read-only invariants workflow, no bypass actor, ADR-0011.** `worklog-invariants` now declares `permissions: contents: read`; it inherited repo-default write, and a commit status named `invariants` or `coverage` from any actor with `statuses: write` satisfies the ruleset (`integration_id` pinning is refused). The dead `User 41898282` bypass actor leaves `merge-when-green-ruleset.json` and the live ruleset. ADR-0011 supersedes ADR-0010, which still claimed Actions pushes derived files straight to `main`: bot PRs will use a maintainer PAT so `pull_request` checks run natively, and the status bridge is deleted in the follow-up PR.

- **`sync` no longer mints a duplicate ticket on a clone with no link memory (#412).** `observe_remote` already listed every remote ticket; it now keeps the marker-to-key map and `remembered_key` consults it as its third source after the log's `external.key` and the per-clone `last_pushed_key`, so the push is an update and the relink path records the missing link event with no extra API call. Colliding markers resolve to the `dedupe` survivor. A probe hit that is closed on the remote closes locally instead of pushing. When the listing fails and the clone has no push memory, creates are skipped for that run and the report says why. A deliberate `worklog unlink` is never undone by the probe. New: `worklog sync --explain <ULID>` prints which source answered and changes nothing; the report counts `relinked`, and a run that created tickets prints the `dedupe --dry-run` hint; `worklog adapter check` says when the clone has no push memory yet. Residual causes stay documented on `remembered_key`: a capped or lagging listing, or two syncers that both observe absence.

- **Retention no longer ping-pongs archived items.** The "already snapshotted" check folded `done.jsonl` alone, so every archived item looked changed on any active night, got a fresh snapshot back in `done.jsonl`, and was re-archived a period later next to its old line (v0.24.10 review P0; first evictions were due 2026-10-17). The check now folds `done.jsonl + archive.jsonl`; the archive is pruned of reopened items, items refreshed into `done.jsonl`, and older duplicate snapshots (newest `ev` wins). The FIFO cap counts only items with lines in `done.jsonl`, an unparseable `ts` takes no cap slot, a parent is not archived while a child is still in `done.jsonl` or open, a garbage line in `archive.jsonl` is dropped with a warning instead of crashing the nightly job, and ignored `retention:` values warn. `merge-check` folds the archive so an archived owner still blocks a duplicate link; an untracked `archive.jsonl` now counts as dirty. Spec §7 renumbered: evict is step 7, verify steps 8 and 9.

Live design docs for this release regenerate after the tag through the design-docs skill in release mode, and the freshness gate in `doc-verify --strict` blocks the next release if that PR does not land. The v0.24.10 pair and its freeze note landed in #440 with this release's changes. Bot-PR identity (#437) and CI-owned sync (#438) are complete but wait on the `WORKLOG_BOT_PAT` secret; they ship in the next release.

## 0.24.10 — 2026-09-02

- **Bot compact PRs land without a maintainer click.** GITHUB_TOKEN `pull_request` runs sit `action_required` (#403, #408). `workflow_dispatch` of worklog-invariants does run and produces check-runs on the SHA, but those check-runs do not appear on the PR (`statusCheckRollup` empty, BLOCKED on #408). Commit statuses named `invariants` and `coverage` do satisfy the merge-when-green ruleset (#408 merged that way, MERGE, 2 parents). compact.yml and post-merge.yml now dispatch, wait, then post those statuses via `plugin/scripts/associate-pr-checks.sh`. `statuses: write` added. Never squash (ADR-0008).

- **Nightly compact survives a missing archive.jsonl.** `git add .work/archive.jsonl` is fatal when retention has never evicted (runs 33369108436, 33482394234). The add is now guarded; missing archive is the designed default.

- **`merge-when-green` on an already-merged PR exits 0**, not 3. CLOSED still exits 3.

- **MIGRATE_MS matches MIGRATE_TS.** Was 1752883200000 (2025-07-19) while the timestamp said 2026-07-19. Now 1784419200000. Already-migrated ledger events keep their 2025 ULIDs; migrate is one-shot.

- **Retention.** Compaction archives closed items older than epic 730d / story 180d / task 90d (then FIFO cap 1000) into `.work/archive.jsonl`. Never deletes. Verify is `fold(todo+done+archive)`. `worklog show` still finds archived items; the roadmap does not. Plan: `docs/plans/2026-08-30-retention.md`.

- **post-merge.yml parses again.** The python heredoc that wrote the sync comment started at column 0, which YAML forbids inside `run: |`. GitHub rejected the file at L57 on 0295c50, so the PR-closed job never ran. The comment is now an indented `echo`/`cat` write still posted via `--body-file`.

- **Merge pipeline actually lands.** `worklog sync --report` is an alias of `--dry-run` (print drift, change nothing) — post-merge CI, the merge-green skill, and the spec all invoked a flag that did not exist. Compact and post-merge no longer `git push` main: GITHUB_TOKEN cannot bypass the merge-when-green ruleset (User 41898282 does not exempt the Actions installation token; Integration 15368 is 422). Both jobs open a PR and arm `gh pr merge --auto --merge`. post-merge has a concurrency group, verifies after `git add`, and posts the sync comment via `--body-file` (no literal `\\n`).

- **Positioning.** README Why leads with frozen plans and `git_hash` provenance, not the JSONL log or a graph-engineering identity claim. New section compares WikiTicket with beads, spec-kit / OpenSpec, and GitHub Projects. `docs/graph-engineering.md` is an essay, not the product thesis.

- **Truth hygiene.** Spec §5.3/§6 match fold.py and ADR-0007 (`ev` is a total order after dedupe; compaction watermark is per-item `snapshot.through`). `status-report` is shipped (§12, §18 step 10). Adapter exit 3 never auto-clears `external` (ADR-0004). HOSTS.md lists the live Cursor events; PORTS.md says both hook manifests nest under `hooks`. A plan is the why of a piece of work; an ADR is the why of a standing decision. New design freezes are a tag+hash+delta note, not a 250KB copy; existing dated copies stay frozen.

- **triggers: config block.** `worklog triggers <event>` is the dispatcher for when generation happens (`plan-capture`, `pr-open`, `pr-merge`, `release`, `status-report`). Skills read the command instead of hardcoding. `pr-merge` is honored in post-merge CI. `release.sync_docs` / `sync.push_on_capture` / `status.publish` are legacy fallbacks; this repo's config uses `triggers:` only.

- **OKF / second-brain write path evicted.** `bin/okf_write.py`, `plugin/scripts/brain_session.py`, the `worklog-session` skill, and `/worklog:session` are gone. Knowledge-tree writes live in [okf-plugin](https://github.com/SpillwaveSolutions/okf-plugin) and [second-brain-core](https://github.com/SpillwaveSolutions/second-brain-core). `docs/ONBOARDING.md` is a WikiTicket first-hour guide. ISOLATION / GROK_BOT / CURSOR / Deep Agents docs point there. `bin/session.py` stays (worklog session registry).

- **wiki-plan owns frozen-guard and render-hash skip.** `worklog wiki-plan` reads the ia-render manifest and the folded ledger and prints `{publish, skip, frozen_violations}`. Exit 1 on frozen source_hash drift — do not publish. A frozen page whose banner moved (new render_hash, matching source_hash) is in `publish`. wiki-publish skill runs the command instead of hashing files.

- **Native auto-merge when green (ADR-0010).** Required checks on `main` (`invariants`, `coverage`), merge-commit only (ADR-0008), `allow_auto_merge` on. `worklog-post-merge` regenerates roadmap/index after a green merge and posts `sync --report`. The poll loop is fallback. Release stamp, provenance-backfill, and item-close land as one PR.

- **Wiki ledger is JSONL, union-merge.** `.work/published.json` (a 308KB JSON dict with no merge strategy) is now `.work/published.jsonl`: append-only events, last-write-wins per key, `merge=union`. `worklog wiki-add` / `wiki-record` / `wiki-get` own the file; the wiki-publish skill must not hand-edit it. Leftover JSON migrates on first write with deterministic ULIDs (#392).

- **Compaction preserves open sync conflicts.** Snapshots are built from public fields, which stripped `_conflicts`; the nightly compact then verified the stripped form and silently dropped every open conflict. Compact now re-emits `conflict` events above each snapshot and verifies the private map too.
- **Write envelope, flock, monotonic ULIDs.** `worklog` byte-caps the whole encoded event (PIPE_BUF 4096), checks `os.write`, and holds `.work/.lock` across append so a concurrent compact cannot replace the inode mid-write. `ulid.new()` increments entropy inside the same millisecond so create-then-update cannot fold out of order.
- **Merge bootstrap self-heals.** SessionStart doctor writes `merge.ours.driver` and `core.hooksPath` (absolute in linked worktrees). `doctor --fix-wiring` does the same on demand; `init.sh` is worktree-aware.
- **Sync correctness.** Pull holds the since-cursor when ingest/conflict writes fail; `--keys` is forwarded to the adapter as a point query; `WORKLOG_TICKET_PROJECT` is exported from `ticketing.project` when unset. GitHub `to_line` emits a readable body (so remote body edits conflict instead of being clobbered) and warns at the 1000-issue listing cap.
- **Faster merge.** `merge-when-green` arms `gh pr merge --auto --merge` up front and polls at 60s as fallback. Never squash (ADR-0008).
- **Cursor port.** `cursor-hooks.json` paths resolve against the plugin root (`./hooks/scripts/...`). Host-parity test is a real unittest in CI. `.grok-plugin/marketplace.json` locksteps to 0.24.9.
- **Version lockstep 0.24.10.** Plugin manifests, `bin/worklog`, both skill trees, and the README marker all read 0.24.10.

Released with `trace-check --strict` gaps on historical work, plus this-wave items that are unplanned (no plan) and local-only (no external ticket). This-wave PR/commit links were recorded before the stamp. Reported and accepted rather than skipped silently. `doc-verify --strict` findings on frozen documents do not gate (ADR-0009). Live design docs regenerate after the tag.

## 0.24.9 — 2026-08-27

- **Push-only sync absorbs tracker-only tickets and closed-on-remote drift (#385).** `worklog sync` (including `--push-only`) lists remote tickets with no worklog marker as a first-class drift class and prints the `worklog adopt --system … --key …` repair. A linked ticket that is closed remotely while the log item is still open is closed locally (`worklog close`) instead of pushing the open state back over it. `worklog adopt` creates the log item, links it, and stamps the ULID marker so the next push updates. Docs: never `gh issue create` / `gh issue edit` on a worklog-managed tracker — child worktrees add via `worklog` or they do not file tracker issues.
- **Version lockstep 0.24.9.** Plugin manifests, `bin/worklog`, both skill trees, and the README marker all read 0.24.9.

Released with `trace-check --strict` gaps on historical work (none of it from this wave). Reported and accepted rather than skipped silently. `doc-verify --strict` findings on frozen documents do not gate (ADR-0009). Live design docs regenerate after the tag.

## 0.24.8 — 2026-08-26

- **Lost-link sync no longer mints a second ticket (#382).** Create-vs-update now uses `remembered_key`: folded `external.key` if present, otherwise `last_pushed_key` in gitignored `.work/sync-state.json`. A checkout that throws away an uncommitted `link` event updates the original ticket and `record_link` restores the folded pointer. `worklog unlink` clears `last_pushed_*` so a deliberate unlink still files fresh, including for closed items that must not be re-filed.
- **`worklog dedupe` collapses the extras #382 already minted (#383).** Groups by marker ULID, classifies agreed vs mixed-state conflicts, and with `--collapse-agreed` closes extras (pointer in the resolution, never deletes) and re-links the survivor. Default is dry-run. Same-title twins without a shared marker are low-confidence and never auto-collapsed.
- **Generated files stop conflicting on every concurrent branch (#381).** `.gitattributes` marks `docs/roadmap.md` and `docs/.index/**` `merge=ours` (named driver `git config merge.ours.driver true`, installed by `init.sh` and the commit hook). `pre-merge-commit` regenerates from the union-merged log and stages the result before the freshness gate, so the merge commit names both sides' work.
- **Version lockstep 0.24.8.** Plugin manifests, `bin/worklog`, both skill trees, and the README marker all read 0.24.8.

## 0.24.7 — 2026-08-25

- **Prompt companion pins.** `design-doc-prompt.md`, `code-walkthrough-prompt.md`, and `requirements-doc-prompt.md` now name the same versions as the skill table: `document-specialist` v3.2.2, `design-doc-mermaid` v1.1.1, `plantuml` v1.2.2, `google-docs-style` v1.1.4. PlantUML is leftover types only.
- **Design docs under `docs/design/` (singular) are classified.** `ia.py` matched only `docs/designs/` (plural), so consumer repos that follow the singular convention inventoried `design:0` with no warning and never wrote those files to the publish manifest (#377). Both paths now classify as `design`. The sidecar normalizer stamps `git_hash` from the commit that last touched the file when the artifact did not record one, so `ia-inventory --check` no longer blocks on `missing git_hash` after the path fix. `docs/project_notes/` is classified as `guide` so dated cut notes reach the index instead of vanishing.
- **`init.sh` installs `doc_verify.py`, `provenance.py`, and `hooks/session-end.sh`.** All three were present, wired, and dead — the pre-commit citation guard is a file-existence test, so a missing module looked like a pass, and the upgrade notes pointed `SessionEnd` at a path init never created (#344). The plugin manifest (Claude, Codex, Cursor) now wires `SessionEnd` too. `session-end.sh` reads the hook payload from stdin instead of a heredoc, so it actually ends the session.
- **Bot pushes to main now show up in check history.** The compact job already ran the suite before pushing (0.24.3). `worklog-invariants` now also listens on `workflow_run` of `worklog-compact`, which GitHub does fire for `GITHUB_TOKEN` pushes, so a broken compact commit is a red check on main instead of a silent one (#361).
- **Version lockstep 0.24.7.** Plugin manifests, `bin/worklog`, both skill trees, and the README marker all read 0.24.7.

Released with `trace-check --strict` gaps: 50 historical, plus four from this wave (three unplanned items have no plan link; the classify item does not own #377 because the sidecar-stamp item already does). Reported and accepted rather than skipped silently. `doc-verify --strict` findings on frozen documents do not gate (ADR-0009). Two live-doc drifts on `current_design_doc` (`ia.py` `_scalar` / `is_frozen` line numbers from this wave) — the live pair regenerates after the tag.

## 0.24.6 — 2026-08-24

- **Claude Code packaging pins.** Companion skills now point at the GitHub releases that actually install: `spillwave-documentation-marketplace` v0.2.1 (catalog at `.claude-plugin/marketplace.json` with GitHub source objects), `document-specialist` v3.2.2, `design-doc-mermaid` v1.1.1, `plantuml` v1.2.2, `google-docs-style` v1.1.4 (agents is a file array; hooks auto-discover). `ste100` stays v0.1.4. Claude Code can `plugin marketplace add SpillwaveSolutions/spillwave-documentation-marketplace` from GitHub without a local clone.
- **Version lockstep 0.24.6.** Plugin manifests, `bin/worklog`, both skill trees, and the README marker all read 0.24.6.

Released with `trace-check --strict` gaps on historical work (none of it from this wave). Reported and accepted rather than skipped silently. `doc-verify --strict` findings on frozen documents do not gate (ADR-0009); live design docs regenerate after the tag.

## 0.24.5 — 2026-08-24

- **Mermaid-first design docs.** Architecture docs, code walkthroughs, and requirements now require the Spillwave documentation suite: `document-specialist` v3.2.1 writes the prose (STE100 default; Google style only when named) and owns wireframes; `design-doc-mermaid` v1.1.0 is the default for flowchart, sequence, class, ER, state, C4, and component views; `plantuml` v1.2.1 is leftover types only (Salt wireframes, use case, timing, ArchiMate, nwdiag, WBS) and always PNG or SVG. Install from `spillwave-documentation-marketplace` v0.2.0.
- **Wiki vs Confluence diagrams.** GitHub wiki keeps fenced mermaid and uploads PlantUML images with the page. Confluence uploads images for both mermaid and PlantUML. A wiki page that points at a missing `docs/diagrams/*.png` is a publish defect.
- **Requirements prompt.** `design-docs` now ships `requirements-doc-prompt.md` for SRS and PRD, using the same companion skills as the design doc and walkthrough.
- **Hard bans in both voice packs.** No em dash. Do not start a sentence with So, That, Thus, or Hence.

Released with `trace-check --strict` gaps on historical work (none of it from this wave). Reported and accepted rather than skipped silently. `doc-verify --strict` findings on frozen documents do not gate (ADR-0009); live design docs regenerate after the tag.

## 0.24.4

- Three-host hooks: Codex + Cursor-native when Claude hooks exist.


## 0.24.3 — 2026-08-18

- **The Stop hook can see a log you already committed.** Its proof that a session recorded work was an *uncommitted* change to `.work/todo.jsonl`, so the rhythm the policy asks for — record first, then commit — erased the evidence and the session got blocked. `SessionStart` now stamps the commit the session began at into the session registry, and `Stop` diffs the log against that fixed point. The marker never moves on later heartbeats, and a missing or unresolvable marker falls back to `HEAD`, which is the behavior this hook has always had. Trade-off, taken deliberately: a session that pulls someone else's log changes now also reads as having recorded something — a missed nag, where the old direction refused to let a correct session finish its turn.
- **The nightly compaction job checks itself before it pushes.** A push made with the default `GITHUB_TOKEN` triggers no other workflow, so `worklog-invariants` never ran on the commit that job creates. `main` sat red for two days that way. The job now runs `hooks/pre-commit`, the merge-integrity check and the full suite first, so a bad compaction never lands. It still does not produce a run in `main`'s check history — only a credential that is not `GITHUB_TOKEN` can — and that residual gap stays tracked.
- **`--keys` is documented as what it is.** Sync scope is *open* ∪ *hash-dirty* ∪ `--keys`: the flag widens a run and can never narrow one. The help text and `docs/worklog-spec.md` now say so, including why no narrowing flag exists — a sync that skipped dirty items would leave the tracker further from the log, which is the drift `sync` exists to close. No behavior change.
- **Version lockstep repaired.** 0.24.2 bumped two of eight version sources; `plugin/plugin.json`, both plugin manifests, all fourteen skill frontmatters, `bin/worklog` and the README marker were left behind. All eight now agree.

Released with 50 `trace-check --strict` gaps across 29 items — missing PR, ticket and plan links on historical work, none of it from this wave. Reported and accepted rather than skipped silently.

## 0.24.2 — 2026-08-17

- **Cursor host.** `.cursor-plugin/plugin.json` (Cursor Plugins) plus `.cursor/rules/second-brain.mdc`. Docs: `docs/CURSOR.md`. `docs/GROK_BOT.md` now covers Grok Bot spawning Cursor cloud agents.

