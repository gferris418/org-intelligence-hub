# Opportunity Register

One Markdown file per opportunity: `OPP-<YEAR>-<SEQ>.md` (e.g., `OPP-2026-001.md`), created from `templates/opportunity.md`.

## Rules

- Create an `OPP-*` record only after the intake skill (`skills/intake-opportunity/SKILL.md`) has checked the registry and existing records for a match, and the owner has confirmed creation.
- Tag every record with its dimensions: `own_company_id`, `country_code`, `sector`, `domain`, `industry`.
- Reference entities only by canonical IDs (`OWN-*`, `ENT-BUY-*`, `ENT-SUP-*`, `PRD-*`). Add new aliases to `registry/` instead of inventing new names.
- Every factual claim (deadline, value, requirement) carries a source and a provenance tier: `verified`, `reported`, or `inferred`.
- Scores follow `policies/scoring-rubric.md` and record the rubric version used.
- Bid/no-bid decisions are logged in `registers/decisions/` and linked from the opportunity.
- When an opportunity is won, create a `PRJ-*` entry in `registry/projects.yaml` and a workspace in `registers/projects/`.
- Opportunities may be mirrored to Linear; this register remains the source of truth for the record content.

## Frontmatter fields

```yaml
id: OPP-2026-001
title: ""
status: signal | hypothesis | pre_solicitation | intake | qualifying | pursuing | submitted | won | lost | no_bid | cancelled
own_company_id: OWN-...
buyer_id: ENT-BUY-...
country_code: <CC>
sector: null
domain: null
industry: null
product_ids: []
supplier_candidates: []
tender_reference: null
deadline: null
estimated_value: null
currency: null
source_refs: []
focus_pack: null
focus_status: in_focus | out_of_focus | no_focus_list
fit_score: null
rubric_version: null
confidence: null
owner: null
linear_ref: null
decision_ids: []       # DEC-* decisions about this opportunity (Markdown link list)
version: 1
steward: null
source_of_record: null
verified_at: null
created_at: YYYY-MM-DD
updated_at: YYYY-MM-DD
retention_class: null      # permanent | project_plus_5y | tender_plus_2y | ephemeral_90d
confidentiality_tier: Internal   # Public | Internal | Confidential-NDA | Restricted
```
```

## Sequence

Next sequence for 2026: `001` (no opportunities recorded yet).
