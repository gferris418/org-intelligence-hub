# Policy: Intake Workflow

Hybrid clarification decision tree for incoming prompts, emails, and documents.

## Operating rule

Hybrid questioning: **batch** independent clarifying questions together, and **wait sequentially** whenever an answer changes the next branch.

## Decision tree

1. **Intent** — Is this (a) general research or (b) a business opportunity?
   - (a) → Knowledge loop (below).
   - (b) → Step 2.
2. **Scope** — Country, buyer (`ENT-BUY-*`), product (`PRD-*`), tender reference/deadline if given.
   - Buyer unknown → ask for buyer before buyer-specific questions.
   - Unresolvable entity → propose new canonical ID + aliases; confirm before adding.
3. **Existing records** — Check `registers/opportunities/`, `registers/decisions/`, registry, and Neon.
   - Match found → present it; ask whether to update.
4. **Create** — Draft from `templates/opportunity.md`; **owner confirms** before creating `OPP-*`; mirror to Linear if approved.
5. **Suppliers** — Research manufacturers/suppliers; map to `ENT-SUP-*`; present ranked shortlist with sources.
6. **Assignment & outreach** — After owner approval, create staff task; prepare outreach draft. External sends always need human approval.

## Knowledge loop (research requests)

1. Query internal knowledge first (`knowledge/`, registry, Neon) by domain, industry, sector, and canonical ID.
2. Fill gaps from live web research; synthesize into an intelligence note with sources.
3. Ask whether to subscribe to that sector, ministry, or subject.
4. On approval, add a subscription entry to `catalog/subscriptions.yaml` for overnight collection.

## Intake & pursuit steps (summary)

| Step | Action | Gate |
|---|---|---|
| 1 | Clarify intent | — |
| 2 | Scope country and buyer | — |
| 3 | Check existing database and registry | — |
| 4 | Confirm and log in Opportunity Register | Owner confirmation |
| 5 | Research manufacturers and shortlist | — |
| 6 | Assign staff and trigger outreach | Owner approval; sends require human approval |

## Win-to-delivery handoff

When an opportunity is won:
1. Convert the `OPP-*` record into a `PRJ-*` workspace using `templates/project-delivery.md`.
2. Add it to `registry/projects.yaml`; mirror milestones to Linear.
3. Link project emails via the `[PRJ-...]` subject tag.
4. Surface only actionable updates (supplier delay, customer request, approval needed).
