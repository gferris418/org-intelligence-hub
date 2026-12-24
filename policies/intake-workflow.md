# Policy: Intake Workflow

Hybrid clarification decision tree for incoming prompts, emails, and documents. Domain-neutral: applies to any operating company, country, sector, or domain.

## Operating rule

Hybrid questioning: **batch** independent clarifying questions together, and **wait sequentially** whenever an answer changes the next branch.

## Decision tree

0. **Dimensions** — Establish, from the input or by asking: our operating company (`own_company_id`), country (`country_code`), and sector/domain. If only one own company exists or the context is clear, confirm rather than re-ask.
1. **Intent** — Is this (a) general research or (b) a business opportunity?
   - (a) → Knowledge loop (below).
   - (b) → Step 2.
2. **Scope** — Buyer (`ENT-BUY-*`), product/capability (`PRD-*`), tender or request reference and deadline if given.
   - Buyer unknown → ask for buyer before buyer-specific questions.
   - Unresolvable entity → propose new canonical ID + aliases; confirm before adding.
3. **Existing records** — Check `registers/opportunities/`, `registers/decisions/`, registry, and Neon, filtered to the active dimension slice.
   - Match found → present it; ask whether to update.
   - Check active decisions about the buyer/product that affect whether to pursue.
4. **Create** — Draft from `templates/opportunity.md` with all dimension tags; **owner confirms** before creating `OPP-*`; mirror to Linear if approved.
5. **Suppliers** — Research manufacturers/suppliers; map to `ENT-SUP-*`; present ranked shortlist with sources.
6. **Assignment & outreach** — After owner approval, create staff task; prepare outreach draft. External sends always need human approval.

## Upstream pre-solicitation opportunities

Opportunities can be tracked before a formal solicitation, in public, private, and institutional markets:
- `signal`: an early indication (a stated need, programme, project, budget line, or approval) that a procurement or commercial opportunity may emerge.
- `hypothesis`: a reasoned expectation that it will materialize, recorded with `hypothesis_rationale` and a provenance tier (`verified`, `reported`, `inferred`).
- `pre_solicitation`: a known upcoming solicitation, for example after an RFI or market sounding (`upstream_signal_type`, `programme_ref`, `expected_solicitation_date`).

Upcoming contract renewals (`v_upcoming_renewals`) are a source of upstream signals.

Upstream records follow the same discipline as formal opportunities: canonical `OPP-*` IDs, dimension tags, canonical entity IDs, provenance, and the same owner confirmation before an `OPP-*` record is created. When the formal solicitation appears, update the same record's status (for example to `intake`) instead of creating a duplicate.

## Knowledge loop (research requests)

1. Query internal knowledge first (`knowledge/` packs for the active slice, registry, Neon) by dimensions and canonical ID.
2. Fill gaps from live web research; synthesize into an intelligence note with sources.
3. Ask whether to subscribe to that sector, buyer organization, country, or subject.
4. On approval, add a subscription entry to `catalog/subscriptions.yaml` for overnight collection.

## Intake & pursuit steps (summary)

| Step | Action | Gate |
|---|---|---|
| 0 | Establish dimensions (company, country, sector/domain) | — |
| 1 | Clarify intent | — |
| 2 | Scope buyer and product | — |
| 3 | Check existing records and active decisions | — |
| 4 | Confirm and log in Opportunity Register | Owner confirmation |
| 5 | Research manufacturers and shortlist | — |
| 6 | Assign staff and trigger outreach | Owner approval; sends require human approval |

## Win-to-delivery handoff

When an opportunity is won:
1. Convert the `OPP-*` record into a `PRJ-*` workspace using `templates/project-delivery.md`, carrying over its dimension tags.
2. Add it to `registry/projects.yaml`; mirror milestones to Linear.
3. Link project emails via the `[PRJ-...]` subject tag.
4. Surface only actionable updates (supplier delay, customer request, approval needed).
5. Record the win decision (or link the existing bid decision outcome) in `registers/decisions/`.
6. At project close, capture a lessons-learned review (`templates/lessons-learned.md`, linked to the `PRJ-*`).

## Tender close-out (lost, no-bid, or cancelled)

When an opportunity ends as lost, no-bid, or cancelled:
1. Update the `OPP-*` status and record the outcome in `registers/decisions/` if a decision was made.
2. Capture a lessons-learned review from `templates/lessons-learned.md` (`LL-<YEAR>-<SEQ>`, `linked_record_id` = the `OPP-*`, `outcome_type` = `lost`, `no_bid`, or `cancelled`), including why the outcome happened and what to repeat or avoid.
3. Put proposed policy, rubric, or taxonomy changes in the review's "Actionable Policy / Rubric Updates" section; apply them only through a pull request with owner approval.

See `policies/information-science.md`, section 17 (Knowledge Management).
