---
id: OPP-YYYY-NNN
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
                       # - {lot_id: stable-key, lot_no: 1, title: "<lot title>", product_ids: [PRD-...], estimated_value: null, currency: null}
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
department_owners: []     # optional: departments accountable, e.g. [Operations, Finance]
stage: null               # optional lifecycle stage when it differs from status
security_classification: null   # optional: Public | Internal | Confidential-NDA | Restricted (defaults to confidentiality_tier)
sharepoint_folder: null   # optional pointer, e.g. SharePoint/<OWN-COMPANY-SLUG>/02-Opportunities/OPP-YYYY-NNN_<short-slug>/
file_store_uri: null     # optional vendor-neutral pointer to the PORT-FILES folder (policies/tool-portability.md); sharepoint_folder is a backward-compatible alias
external_refs: {}        # optional vendor IDs by adapter, e.g. {linear: "<issue id>"}; never used as primary keys or cross-record links
related_entities: []      # optional Obsidian/Graphify wikilinks, e.g. ["[[ENT-BUY-BD-NAVY]]", "[[PRD-MAR-VTS]]"]
decision_ids: []       # DEC-* decisions about this opportunity (Markdown link list)
version: 1
steward: null
source_of_record: null
verified_at: null
created_at: YYYY-MM-DD
updated_at: YYYY-MM-DD
retention_class: null      # permanent | project_plus_5y | tender_plus_2y | ephemeral_90d
confidentiality_tier: Internal   # Public | Internal | Confidential-NDA | Restricted
---

# <Opportunity title>

## Summary

_What is being requested or procured, by whom, for which of our companies, and by when._

## Buyer

- Canonical ID:
- Name as written in source:

## Products / requirements

| Product ID | Requirement (as stated in source) | Source | Provenance tier |
|---|---|---|---|
| PRD-... | | | verified / reported / inferred |

## Key dates

| Event | Date | Source |
|---|---|---|
| Published | | |
| Submission deadline | | |

## Existing records checked

_Prior OPP-*, past opportunities, decisions, and known suppliers reviewed, with results._

## Supplier shortlist

| Supplier ID | Name | Reason | Source | Provenance tier |
|---|---|---|---|---|
| ENT-SUP-... | | | | |

## Scoring

| Criterion | Score (0–5) | Justification | Sources |
|---|---|---|---|
| Focus fit | | | |
| Technical capability fit | | | |
| Supplier access | | | |
| Buyer history & relationship | | | |
| Timeline feasibility | | | |
| Commercial attractiveness | | | |

Fit score: · Rubric version: · Confidence: · Evaluator checked:

## Open questions

## Approvals

| Gate | Status | By | Date |
|---|---|---|---|
| Create OPP record | pending | | |
| Staff assignment | pending | | |
| Outreach draft | pending | | |
| External send | pending | | |

## Decision

_Link to registers/decisions/DEC-*.md when decided._

## Upstream signal / hypothesis

_For `signal`, `hypothesis`, or `pre_solicitation` records: the upstream signal (`upstream_signal_type`), programme/project/budget reference, rationale, provenance tier, and expected solicitation date. Upstream records follow the same canonical ID and approval discipline as formal opportunities._

| Signal type | Programme / project / budget ref | Rationale | Provenance tier | Expected solicitation date | Source |
|---|---|---|---|---|---|
| | | | verified / reported / inferred | | |

## Competitors

_Organizations expected to compete for this opportunity, by canonical ID. Use the existing `ENT-*` / `OWN-*` record; do not create duplicate organization records. The relation `competes_with` (`registry/relations.yaml`) records competition between organizations._

| Org ID | Name | Incumbent? | Expected role | Estimated strength | Notes | Source |
|---|---|---|---|---|---|---|
| ENT-... | | yes / no | prime bidder / consortium member / subcontractor / other | high / medium / low / unknown | | |

## Post-award

_Record for every tracked opportunity once the outcome is known (won, lost, no-bid, cancelled, withdrawn) or while pending. Award records use `AWD-YYYY-NNNN` IDs (schema `schemas/opportunity-award.schema.json`, table `opportunity_awards`). Renewal windows feed future pre-solicitation hypotheses._

| Award ID | Our outcome | Winner (canonical ID) | Winner name as written | Awarded value | Currency | Award date | Contract start | Contract end | Renewal window | Post-award status | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AWD-YYYY-NNNN | won / lost / no_bid / cancelled / withdrawn / pending | ENT-... / OWN-... | | | ISO 4217 | | | | | active / delayed / extended / disputed / completed / terminated / unknown | |
