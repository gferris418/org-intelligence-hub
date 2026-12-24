# Opportunity Register

One Markdown file per opportunity: `OPP-<YEAR>-<SEQ>.md` (e.g., `OPP-2026-001.md`), created from `templates/opportunity.md`.

## Rules

- Create an `OPP-*` record only after the intake skill (`skills/intake-opportunity.md`) has checked the registry and existing records for a match, and the owner has confirmed creation.
- Reference entities only by canonical IDs (`ENT-BUY-*`, `ENT-SUP-*`, `PRD-*`). Add new aliases to `registry/` instead of inventing new names.
- Every factual claim (deadline, value, requirement) carries a source and a provenance tier: `verified`, `reported`, or `inferred`.
- Scores follow `policies/scoring-rubric.md` and record the rubric version used.
- Bid/no-bid decisions are logged in `registers/decisions/` and linked from the opportunity.
- When an opportunity is won, create a `PRJ-*` entry in `registry/projects.yaml` and a workspace in `registers/projects/`.
- Opportunities may be mirrored to Linear; this register remains the source of truth for the record content.

## Frontmatter fields

```yaml
id: OPP-2026-001
title: ""
status: intake | qualifying | pursuing | submitted | won | lost | no_bid | cancelled
buyer_id: ENT-BUY-...
country: BD
product_ids: []
supplier_candidates: []
source_refs: []
deadline: null
fit_score: null
rubric_version: null
owner: null
linear_ref: null
created: YYYY-MM-DD
updated: YYYY-MM-DD
```

## Sequence

Next sequence for 2026: `001` (no opportunities recorded yet).
