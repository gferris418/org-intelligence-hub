# Skill: Intake Opportunity

Version: 0.1 · Type: skill (no dedicated tools, loop, or permissions) · Owner approval required at marked gates.

Turns a raw prompt, email, or document (for example, a mention of coastal surveillance radar) into a tracked opportunity, a supplier shortlist, and a staff assignment without losing context.

## Before you start

Read, in order: `state/current.md`, `policies/security-approvals.md`, `policies/intake-workflow.md`, `registry/buyers.yaml`, `registry/products.yaml`, `registry/suppliers.yaml`, `catalog/storage-routing.yaml`.

## Operating rule: hybrid clarification

- **Batch** independent clarifying questions into one message.
- **Wait sequentially** whenever an answer changes which question comes next (branching).
- Do not ask for information you can resolve from the registry, existing records, or the input itself.

## Steps

### 1. Clarify intent (Router)

Ask whether the input is:
- **(a)** general company/product/market research, or
- **(b)** an upcoming business opportunity.

If (a): switch to the knowledge loop — search `knowledge/` and Neon first, fill gaps with sourced web research, and offer a recurring subscription (see `catalog/subscriptions.yaml`). Stop this skill.

### 2. Scope country, buyer, and product

If (b), identify:
- Target country (ISO code, e.g., `BD`).
- Buyer → resolve to `ENT-BUY-*` using `registry/buyers.yaml` and its aliases.
- Product/capability → resolve to `PRD-*` using `registry/products.yaml`.
- Any tender reference, deadline, or source document provided.

If the buyer or product cannot be resolved, ask. If it is genuinely new, propose a new canonical ID and aliases, and ask for confirmation before adding it to the registry.

Branching example: if the buyer is unknown, ask for the buyer before asking buyer-specific questions (deadline format, procurement channel).

### 3. Check existing records (registry + database)

Before creating anything, look up:
- Existing `OPP-*` records in `registers/opportunities/` (and Neon `opportunities`, if connected) for the same buyer, product, or tender reference.
- Past tenders and known suppliers linked to this buyer/product (`entity_edges`, `registers/decisions/`).
- Prior decisions and assumptions that explain why similar opportunities were bid or skipped.

If a match exists, present it and ask whether to update it instead of creating a new record.

### 4. Confirm and log the opportunity (approval gate)

If no match exists:
1. Draft the record using `templates/opportunity.md` with canonical IDs and sources (provenance tier on each fact).
2. **Ask the owner to confirm creation.**
3. On confirmation, assign the next `OPP-<YEAR>-<SEQ>`, save it in `registers/opportunities/`, and mirror it to Linear if Linear is connected and approved.
4. Emit an event (or note in the record) so async workers can index and tag it later.

### 5. Research manufacturers and shortlist suppliers

- Search for qualified manufacturers and suppliers for the `PRD-*` items.
- Map each to an existing `ENT-SUP-*` ID, or propose a new one with source and provenance tier (new suppliers start as `candidate`).
- Present a ranked shortlist with reasons and sources. Do not state unverified claims as fact.
- Adding a supplier to `registry/suppliers.yaml` requires owner confirmation.

### 6. Score fit (optional at intake)

Apply `policies/scoring-rubric.md`, record the score and rubric version on the opportunity. Have the score checked against the rubric by a separate evaluator pass before presenting high-stakes recommendations.

### 7. Assign staff and prepare outreach (approval gates)

Only after the owner approves:
- Assign the designated employee a Linear task.
- Prepare an outreach brief / email **draft**.

**Never send email or contact suppliers or buyers automatically.** External sends require explicit human approval (see `policies/security-approvals.md`).

## Output

- Resolved canonical IDs (buyer, products, suppliers).
- `OPP-*` record created or updated (after confirmation), or a clear statement that creation was declined/deferred.
- Supplier shortlist with sources.
- Pending approvals listed explicitly.
- Update to `state/current.md` if the session ends.

## Stop conditions

- Stop and ask if intent, buyer, or product is ambiguous after one clarification round.
- Stop before any write the owner has not confirmed.
- Stop and escalate if the input appears to contain credentials or restricted material.
