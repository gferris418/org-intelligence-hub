---
id: NOTE-YYYYMMDD-NNN
title: ""
own_company_ids: []   # OWN-<COUNTRY>-<SLUG> values this note relates to
country_code: null    # ISO 3166-1 alpha-2
format: email | tender_notice | tender_document | article | brochure | meeting_note | contract | other
domain: ""
industry: ""
sector: ""
entity_ids: []
opportunity_ids: []
project_ids: []
source:
  type: url | email | document
  ref: ""
  raw_location: ""   # e.g., SharePoint link; raw file stays in its storage route
published_at: null
effective_date: null
captured_at: YYYY-MM-DD
provenance_tier: verified | reported | inferred
captured_by: ""
subscription_id: null
classification_status: classified | unclassified
content_state: draft       # draft | reviewed | active | superseded | archived (editorial lifecycle, not workflow status)
steward: null              # content owner accountable for this note
retention_class: null      # permanent | project_plus_5y | tender_plus_2y | ephemeral_90d
confidentiality_tier: Internal   # Public | Internal | Confidential-NDA | Restricted

# --- Optional metadata (schema v7; policies/information-science.md sections 14-15) ---
# Descriptive
language: null             # ISO 639-1, e.g. en, bn
# Structural (attachments / parts; raw files stay in their storage route)
attachments: []            # list of {name, mime_type, storage_uri, content_hash}
# Administrative
mime_type: null            # e.g. application/pdf, message/rfc822
page_count: null           # integer >= 0
content_hash: null         # SHA-256 of the normalized content, 64 lowercase hex characters
# Rights
rights_status: unknown     # public | licensed | confidential | unknown
# Provenance
publisher: null            # publisher, issuing authority, or sending organization
author: null               # author or byline, if stated
dateline: null             # place and date line as published, if any
article_type: null         # breaking_news | report | tender_notice | official_release | analysis | opinion | correspondence | other
source_role: null          # primary (original issuer/eyewitness/official) | secondary (reports or summarizes another source)
canonical_url: null        # canonical URL of the source, normalized (no tracking parameters)
# Deduplication and correction lineage
duplicate_of: null         # NOTE id of the canonical copy, for near-duplicates (syndication, forwarded email)
supersedes_note_id: null   # NOTE id that this update, correction, or retraction replaces
correction_note: null      # what changed and why
---

# <Note title>

## Summary

_Neutral summary of what the source says._

## Key facts

| Fact | Entities | Effective date | Provenance tier |
|---|---|---|---|

## Relevance

_Why this matters for the relevant company, focus buyers/products, or open opportunities._

## Signals

_Demand, budget, procurement, competitor, or supplier signals (label inferences)._

## Conflicts / uncertainties

## Follow-ups

_Questions, candidate subscriptions, or opportunities to review._
