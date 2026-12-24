---
id: LL-<YEAR>-<SEQ>          # e.g. LL-2026-001
title: ""
linked_record_id: null       # OPP-* | PRJ-* | DEC-* this review is about
outcome_type: null           # won | lost | no_bid | cancelled | project_completed | project_closed | other
own_company_id: null         # OWN-<COUNTRY>-<SLUG>
country_code: null           # ISO 3166-1 alpha-2
sector: null                 # canonical slug from registry/taxonomy.yaml, or unclassified
domain: null                 # canonical slug from registry/taxonomy.yaml, or unclassified
industry: null               # canonical slug from registry/taxonomy.yaml, or unclassified
author_person_id: null       # PER-* of the person who wrote the review
captured_at: YYYY-MM-DD
review_participants: []      # optional PER-* IDs of people who took part
confidentiality_tier: Internal   # Public | Internal | Confidential-NDA | Restricted
retention_class: null        # permanent | project_plus_5y | tender_plus_2y | ephemeral_90d
version: 1
steward: null
source_of_record: null
verified_at: null
---

# <Title> — Lessons Learned

## Context & Objective

_What was pursued or delivered, for whom, by which of our companies, and what the objective was. Link the `OPP-*`, `PRJ-*`, or `DEC-*` record and state the outcome._

## What Worked (Repeat)

| Practice | Why it worked | Evidence / source |
|---|---|---|

## What Failed or Surprised (Avoid)

| Issue | Cause (if known) | Impact | How to avoid next time |
|---|---|---|---|

## Reusable Tacit Know-How

_Practical know-how that is hard to write down elsewhere: how the buyer or process really works, timing, unwritten requirements, useful contacts by role. Keep it factual and sourced where possible; label inferences._

## Stakeholder / Supplier Insights

| Party (canonical ID) | Insight | Evidence / source | Confidentiality |
|---|---|---|---|

## Actionable Policy / Rubric Updates

_Proposed changes to policies, the scoring rubric, templates, taxonomy, or subscriptions. Proposals only: changes take effect through a pull request with owner approval._

| Proposal | Target file | Reason | Status |
|---|---|---|---|

## Flagged output (Andon)

Any human or agent may flag a wrong output. Fill this section when the lesson comes from a flagged output.

| Field | Value |
|---|---|
| Flagged by | human / agent (name or role) |
| Flagged output | link or ID of the answer, note, score, or record |
| Reason for the flag | |
| Root cause | glossary / skill / policy / other |
| Root-cause fix | target file and pull request |
| Replay verification | pass / fail, date, commit SHA |
| Permanent eval case | `evals/cases/<case>/case.md` |
