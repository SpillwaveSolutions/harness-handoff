---
id: harness-handoff-customer-market
kind: customer-market
schema: prd-forge/customer-market@1
title: Target customer and market
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
section: 2
order: 20
score: 70
blocking: 0
graded: 2026-12-12
segments:
  - id: S-001
    name: >-
      Teams that run several coding-agent workers on one backlog under a human sponsor, starting with Rick's own planning board
    buyer: >-
      The sponsor, who holds the budget and acts as product owner of the backlog (Rick for the first deployment)
    buyer_persona: PER-003
    user: >-
      Worker agents handing off and resuming tickets, the coordinator that delegates and reconciles, independent reviewers, and people reading the tracker
    user_personas: [PER-001, PER-002, PER-004, PER-005, PER-006]
    size: >-
      One organization with one board today; not yet measured beyond it (Q-015). Each organization is expected to run one board per team.
    size_unit: organizations
    willingness_to_pay: >-
      The sponsor holds the budget: agent session spend and their own hours reconciling handoffs by hand. A handoff that works frees both; no price has been tested.
    adoption_barriers:
      - >-
        Teams already use Wiki Ticket SDD with GitHub Issues, Jira and Azure DevOps and will not accept a rewrite of connectors that work.
      - >-
        A new record that agents must keep current is extra work unless it replaces the free-text status comment.
competitors:
  - name: Wiki Ticket SDD as it is today
    kind: status-quo
    offer: >-
      Backlog, dependencies, per-item compaction, tracker syncing and wiki publishing from a work log kept in the repository.
    our_edge: >-
      A fresh worker can name the next permitted action from the ticket alone; a sponsor can check that claim with the cold-start fixture in section 13.
  - name: Free-text status comments on the board ticket
    kind: status-quo
    offer: >-
      The outgoing worker writes actor, state, next and blockers in a comment, as codex/worker2_sam did on Board #270.
    our_edge: >-
      The checkpoint survives compaction and tracker round trips and marks stale evidence; a sponsor can compare the Book Harness case against both.
  - name: >-
      A plan file kept as a living document (OpenAI's ExecPlans pattern)
    kind: indirect
    offer: >-
      Restart context lives in a plan the agent updates as it works. Source: developers.openai.com/cookbook/articles/codex_exec_plans, cited on issue 430.
    our_edge: >-
      The restart record sits on the ticket the tracker already shows, per ticket rather than per plan.
  - name: >-
      A feature checklist plus progress notes (Anthropic's long-running harness)
    kind: indirect
    offer: >-
      A checklist of features and a separate progress file the next session reads. Source: anthropic.com/research/effective-harnesses-for-long-running-agents, cited on issue 430.
    our_edge: >-
      Evidence is tied to a revision and checked for currency; approval and claims stay with their authoritative records.
why_we_win: >-
  S-001, the sponsor: "When a worker picks up a ticket tomorrow, I want it to do the one right next thing or stop and tell me why, without me re-explaining."
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-problem-opportunity, kind: problem-opportunity, path: ./01-problem-opportunity.md, title: "Problem and opportunity" }
  next: { id: harness-handoff-objectives-metrics, kind: objectives-metrics, path: ./03-objectives-metrics.md, title: "Business objectives and success metrics" }
---

# Target customer and market

One segment for now: teams running several coding-agent workers on one backlog under a sponsor, starting with Rick's planning board. Its size beyond that board is open (Q-015).

## S-001 — Multi-worker backlogs

The sponsor buys; the workers, coordinator, reviewers and tracker readers use it.

## Substitutes

| Substitute | Kind | Our edge |
| --- | --- | --- |
| Wiki Ticket SDD as it is today | status-quo | A fresh worker can name the next permitted action from the ticket alone; a sponsor can check that claim with the cold-start fixture in section 13. |
| Free-text status comments on the board ticket | status-quo | The checkpoint survives compaction and tracker round trips and marks stale evidence; a sponsor can compare the Book Harness case against both. |
| A plan file kept as a living document (OpenAI's ExecPlans pattern) | indirect | The restart record sits on the ticket the tracker already shows, per ticket rather than per plan. |
| A feature checklist plus progress notes (Anthropic's long-running harness) | indirect | Evidence is tied to a revision and checked for currency; approval and claims stay with their authoritative records. |

## Why we win

S-001, the sponsor: "When a worker picks up a ticket tomorrow, I want it to do the one right next thing or stop and tell me why, without me re-explaining."

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

**Why we win:** S-001, the sponsor: "When a worker picks up a ticket tomorrow, I want it to do the one right next thing or stop and tell me why, without me re-explaining."

### Segments in detail

#### S-001

**Name:** Teams that run several coding-agent workers on one backlog under a human sponsor, starting with Rick's own planning board

**Buyer:** The sponsor, who holds the budget and acts as product owner of the backlog (Rick for the first deployment)

**Buyer persona:** PER-003

**User:** Worker agents handing off and resuming tickets, the coordinator that delegates and reconciles, independent reviewers, and people reading the tracker

**User personas:** PER-001, PER-002, PER-004, PER-005, PER-006

**Size:** One organization with one board today; not yet measured beyond it (Q-015). Each organization is expected to run one board per team.

**Size unit:** organizations

**Willingness to pay:** The sponsor holds the budget: agent session spend and their own hours reconciling handoffs by hand. A handoff that works frees both; no price has been tested.

**Adoption barriers:**

- Teams already use Wiki Ticket SDD with GitHub Issues, Jira and Azure DevOps and will not accept a rewrite of connectors that work.
- A new record that agents must keep current is extra work unless it replaces the free-text status comment.

### Competitors in detail

#### Wiki Ticket SDD as it is today

**Kind:** status-quo

**Offer:** Backlog, dependencies, per-item compaction, tracker syncing and wiki publishing from a work log kept in the repository.

**Our edge:** A fresh worker can name the next permitted action from the ticket alone; a sponsor can check that claim with the cold-start fixture in section 13.

#### Free-text status comments on the board ticket

**Kind:** status-quo

**Offer:** The outgoing worker writes actor, state, next and blockers in a comment, as codex/worker2_sam did on Board #270.

**Our edge:** The checkpoint survives compaction and tracker round trips and marks stale evidence; a sponsor can compare the Book Harness case against both.

#### A plan file kept as a living document (OpenAI's ExecPlans pattern)

**Kind:** indirect

**Offer:** Restart context lives in a plan the agent updates as it works. Source: developers.openai.com/cookbook/articles/codex_exec_plans, cited on issue 430.

**Our edge:** The restart record sits on the ticket the tracker already shows, per ticket rather than per plan.

#### A feature checklist plus progress notes (Anthropic's long-running harness)

**Kind:** indirect

**Offer:** A checklist of features and a separate progress file the next session reads. Source: anthropic.com/research/effective-harnesses-for-long-running-agents, cited on issue 430.

**Our edge:** Evidence is tied to a revision and checked for currency; approval and claims stay with their authoritative records.

<!-- /prd-forge:details -->
