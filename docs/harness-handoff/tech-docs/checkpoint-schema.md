---
title: Checkpoint schema
status: draft
prd: ../prd.md
prd_version: "0.3.0"
traces: [FR-001, FR-002, FR-007, FR-008, FR-009, FR-010, FR-011, FR-012, FR-027]
---

# Checkpoint schema

The field on the work item. Resume here is a rendering of the latest entry, not a second copy that can drift without a conflict. History is the list. Compaction keeps every entry of an open item (NFR-004).

Derived from PRD draft 0.3.0. Field names here are the design contract for HH-T-001-1. An ADR may rename them. The refusal strings are the requirement's and stay as written.

## Record

```text
checkpoint_history:
  - recorded_at: timestamp
    recorded_by: worker id
    baseline:
      revision: full commit id
      command: string
      result: green | red
      detail: string          # the failing check when red; empty when green
      ran_at: timestamp
    revision:
      url: absolute URL
      sha: full revision
    next:
      type: action | blocker
      text: string
      link: absolute URL | empty     # required when type is blocker
      cleared_by: string | empty     # required when type is blocker
    evidence:
      - check: string
        result: string
        revision: full revision
    gates:
      - name: string
        state: pending | passed    # absent in older records: pending
        revision: full revision    # written only when named; required when passed
        link: absolute URL
        as_of: timestamp
    claim:
      holder: string
      reader: string
      match: true | false
      link: absolute URL
      as_of: timestamp
    prerequisites:
      - id: string
        state: done | waiting
        link: absolute URL
    verdicts:
      - kind: verdict | approval
        by: string
        revision: full revision | empty
        result: string
    factory_ref:                 # optional
      spec: string
      revision: string           # the consuming workflow's revision
      stage: string
      imports:                   # optional (#156)
        - name: string
          resolved: version | digest   # what the import resolved to on this run
      gates_applied:             # optional (#156)
        - string                 # each gate that actually applied on this run
    gate_override:               # optional (#149); present only when used
      by: worker id
      at: timestamp
      reason: string
    links:                       # optional
      prd: absolute URL | empty
      adr: absolute URL | empty
      design: absolute URL | empty
```

No field is written when it would always be empty. Records written before #173 may carry `evidence[].link` and `gates[].revision` as empty strings; readers ignore both.

The latest entry is the one WF-001 and WF-002 render. Older entries stay addressable for FR-011.

## Validation

Refuse the write, store nothing new, and use these words:

| Condition | Refusal |
| --- | --- |
| `next` names more than one action, or both an action and a blocker | name one next action or one blocker |
| `revision.url` is missing or is a bare number | give the full link |
| Any string matches a credential or token pattern | remove the secret (followed by the matched keyword or token kind and how to reword; the value is never echoed) |
| `next.type` is blocker and `next.link` is empty | link the authoritative record |
| `next.link` (blocker) starts with `http://` | link the authoritative record: the blocker link must start with https:// |
| `claim.link` starts with `http://` | give the full link: the claim link must start with https:// |
| The writer does not hold the claim and `next.type` is action | claim held by {holder} |
| `next.type` is action and the latest checkpoint's read said not permitted, with no `--override-gate` (#149) | the gate says not permitted: record a blocker, or pass --override-gate with a reason |

A blocker write is allowed when the writer does not hold the claim.

Gates, claim, prerequisites, and verdicts are copied from their authoritative records at sync time. The checkpoint shows them. It does not become those records. `claim.as_of` and `gates[].as_of` are the last successful fetch. Q-017 may add a maximum age on top of that timestamp.

## Freshness

- Evidence is current when `evidence.revision` equals `revision.sha`. Otherwise it is stale.
- A verdict covers `verdicts.revision` only. An empty revision covers nothing and displays "verdict: revision unknown".
- A prerequisite with `state: waiting` makes the next action not permitted and displays "waiting on" plus `link`.
- `claim.match: false` displays "claim mismatch", both identities, and `claim.link`, and the next action is not permitted.
- A non-empty pending gate displays "gate pending: {name}" and its link, and the next action is not permitted.
- A passed gate displays "gate passed: {name} at {revision}" and its link. It clears the next action only when `gates.revision` equals `revision.sha`; a gate passed on another revision also displays "{current} not checked", and the next action is not permitted.

## Workflow imports (#156)

A version range can resolve to a newer blueprint while the consuming workflow's revision stays the same. `factory_ref.imports` records what each import resolved to on the recorded run, and `gates_applied` the gates that applied. On resume the reader may name what each import resolves to now (`worklog show --factory-import NAME=RESOLVED`). An import that resolves differently, or that the checkpoint never recorded, displays "Import {name} now resolves to {now}, not {then}: evidence and verdicts recorded for {then} do not cover {now}", and the next action is not permitted, the same rule as stale evidence. The product resolves nothing itself (OUT-003). A `factory_ref` with imports or gates but no spec or stage is refused with "name the workflow spec and stage".

## Empty checkpoint

An item with an empty history displays "no checkpoint: ask the coordinator" and has no next action. Delegation (FR-013) creates children with an empty history on purpose.
