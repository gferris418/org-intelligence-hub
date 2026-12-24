---
id: PRJ-YYYY-NNN
title: ""
opportunity_id: OPP-YYYY-NNN   # origin opportunity (origin_opportunity_id) for the win-to-delivery handoff
own_company_id: null   # OWN-<COUNTRY>-<SLUG>
country_code: null    # ISO 3166-1 alpha-2
sector: null
domain: null
industry: null
buyer_id: ENT-BUY-...
product_ids: []
supplier_ids: []
contract_ref: null
email_tag: "[PRJ-YYYY-NNN]"
linear_project: null
deliverables: []      # [{deliverable_id: stable-key, title: "", status: planned}]; authoritative identity list; table below is a view
department_owners: []     # optional: departments accountable, e.g. [Operations, Finance]
stage: null               # optional lifecycle stage when it differs from status
security_classification: null   # optional: Public | Internal | Confidential-NDA | Restricted (defaults to confidentiality_tier)
sharepoint_folder: null   # optional pointer, e.g. SharePoint/<OWN-COMPANY-SLUG>/03-Active-Projects/PRJ-YYYY-NNN_<short-slug>/
file_store_uri: null     # optional vendor-neutral pointer to the PORT-FILES folder (policies/tool-portability.md); sharepoint_folder is a backward-compatible alias
external_refs: {}        # optional vendor IDs by adapter, e.g. {linear: "<issue id>"}; never used as primary keys or cross-record links
related_entities: []      # optional Obsidian/Graphify wikilinks, e.g. ["[[OPP-YYYY-NNN]]", "[[ENT-BUY-BD-NAVY]]"]
owner: null
status: mobilizing
start_date: null
end_date: null
version: 1
steward: null
source_of_record: null
verified_at: null
retention_class: null      # permanent | project_plus_5y | tender_plus_2y | ephemeral_90d
confidentiality_tier: Internal   # Public | Internal | Confidential-NDA | Restricted
---

# <Project title> — Delivery Plan

## Scope

_What must be delivered, per the contract/PO._

## Parties

| Role | Entity ID | Contact (if needed) |
|---|---|---|
| Buyer | ENT-BUY-... | |
| Supplier | ENT-SUP-... | |

## Milestones

| # | Milestone | Owner | Due | Status | Linear ref |
|---|---|---|---|---|---|
| 1 | Kickoff | | | | |

## Deliverables

| Deliverable | Due | Acceptance criteria | Status |
|---|---|---|---|

## Compliance checkpoints

| Checkpoint | Requirement | Evidence | Status |
|---|---|---|---|

## Communications log (actionable only)

| Date | Source (email ID / document) | Linked ID | Item | Action needed | Status |
|---|---|---|---|---|---|

## Risks & issues

| Risk / issue | Impact | Mitigation | Owner |
|---|---|---|---|

## Decisions

_Links to registers/decisions/._

## Close-out: lessons learned (required)

_When the project is completed or closed, capture a lessons-learned review from `templates/lessons-learned.md` (`LL-<YEAR>-<SEQ>`, `linked_record_id` = this `PRJ-*`), covering what worked, what failed or surprised, reusable know-how, and proposed policy or rubric updates. See `policies/information-science.md`, section 17._

| Lessons-learned ID | Captured at | Author (PER-*) | Status |
|---|---|---|---|
