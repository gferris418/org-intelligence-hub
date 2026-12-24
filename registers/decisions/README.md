# Decision Register (Decision Ontology)

The **Decision Ontology** records what was decided. The Business Ontology (`registry/`) records what exists.

> A decision is **ABOUT** an object, **BINDS** an owner, and **SUPERSEDES** an older one.

Covers bid/no-bid choices, supplier selections, pursuit priorities, commitments, approvals, exceptions, and changes to strategy or policy.

One file per decision: `DEC-<YEAR>-<SEQ>.md` (e.g., `DEC-2026-001.md`), created from `templates/decision.md`.

## Why

Logging **why** each opportunity was pursued or skipped, who decided, on what evidence, and until when, prevents future agents from repeating dead ends and sharpens AI CEO advisor recommendations.

## Agent test

When asked why something was decided (for example, why a contract was renewed), an agent should be able to name:
1. the decision,
2. who approved it (`owner`) and within what `authority_limit`,
3. on what `evidence`, and
4. when it expires (`expires_at`) or is due for review (`review_date`).

If any of these is missing, say so rather than inferring it.

## Decision Ontology fields

| Field | Meaning |
|---|---|
| `target_type` | Type of object the decision is about: `own_company`, `buyer`, `supplier`, `product`, `opportunity`, `project`, `policy`, `subscription`, `other` |
| `target_id` | Canonical ID of that object (e.g., `OPP-2026-001`) |
| `own_company_id` | Our operating company the decision binds (`OWN-*`) |
| `country_code`, `sector`, `domain`, `industry` | Dimension tags |
| `owner` | Person or role accountable for the decision |
| `authority_limit` | Scope or limit within which the owner may decide (e.g., value ceiling, scope) |
| `state` | `proposed` → `active` → `superseded` |
| `supersedes_decision_id` | Older `DEC-*` this decision replaces, or null |
| `evidence` | Sources with provenance tier (`verified`, `reported`, `inferred`) |
| `review_date` | When the decision should be reviewed |
| `expires_at` | When the decision stops being valid, if time-limited |
| `outcome` | `pending`, `won`, `lost`, `not_applicable` (filled in when known) |

## Rules

- Record the decision at the time it is made, not afterwards.
- Agents may only create decisions in `state: proposed`. Moving to `active` requires approval by someone with authority (`policies/security-approvals.md`).
- Do not rewrite past decisions. To change one, create a new decision with `supersedes_decision_id` pointing to the old one, and set the old one's `state` to `superseded`.
- A decision past its `expires_at` is not treated as active; flag it for review.
- Update `outcome` when the result is known so scoring can be recalibrated (`policies/scoring-rubric.md`).

No decisions recorded yet.
