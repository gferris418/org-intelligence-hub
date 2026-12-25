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
status: intake         # signal | hypothesis | pre_solicitation | intake | qualifying | pursuing | submitted | won | lost | no_bid | cancelled
own_company_id: null   # OWN-<COUNTRY>-<SLUG>
buyer_id: ENT-BUY-...
country_code: null    # ISO 3166-1 alpha-2
sector: null
domain: null
industry: null
product_ids: []
lots: []               # optional: one OPP per tender reference; list lots here unless scored, bid, or awarded independently
                       # - {lot_no: 1, title: "<lot title>", product_ids: [PRD-...], estimated_value: null, currency: null}
supplier_candidates: []
competitors: []        # details per competitor, e.g. [{org_id: ENT-..., is_incumbent: false, expected_role: null, estimated_strength: unknown, notes: null}]
competitor_ids: []     # canonical org IDs (ENT-BUY-*, ENT-SUP-*, OWN-*) expected to compete; an organization can be a partner on one bid and a competitor on another
# Upstream pre-solicitation provenance (optional; used while status is signal, hypothesis, or pre_solicitation)
upstream_signal_type: null       # need | programme | project | budget | approval | rfi_market_sounding | formal_solicitation | other
programme_ref: null              # programme, project, or budget line reference
hypothesis_rationale: null       # why we believe a procurement/commercial opportunity will materialize
hypothesis_provenance_tier: null # verified | reported | inferred
expected_solicitation_date: null # YYYY-MM-DD, optional
tender_reference: null
deadline: null         # date; record submission time and time zone in the Submission deadline row below
estimated_value: null
currency: null         # ISO 4217, 3 uppercase letters, e.g. USD, BDT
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

## Sequence

Next sequence for 2026: `001` (no opportunities recorded yet).

## Pre-Neon award summaries

Neon is live (independently verified schema v15 as of 2026-12-25 ~02:50 UTC / 08:50 UTC+6), but Git to Neon sync is not configured yet, so `AWD-*` award summaries live in the **Post-award** section of the linked `OPP-*` record. Git stays the source of truth for these records; they sync one way, Git to Neon, once sync is configured (see `db/README.md`).
