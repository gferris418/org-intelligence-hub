# Domain Pack (starter): Bangladesh Maritime & Government Procurement

Pack ID: `bd-maritime-gov` · Status: starter pack, starting notes only (scope). This file intentionally contains **no facts, figures, or statistics**. Add content only with a source and provenance tier.

## This is one pluggable domain pack among many

The core of this repository (policies, skills, templates, schema) is **domain-neutral**. Country-, sector-, and domain-specific knowledge lives in modular packs under `knowledge/domains/`. This pack is the first starter pack, chosen by the owner on 2026-12-24. Other countries, sectors, domains, or industries get their own packs without changing core rules.

Pack conventions:
- One pack per country + domain combination, named `<country_code>-<domain-slug>` (for example `bd-maritime-gov`). This file keeps its original name for continuity; new packs may use a folder such as `knowledge/domains/<country_code>-<domain-slug>/README.md`.
- A pack lists its focus buyers and products by canonical ID; the entries themselves live in `registry/`, tagged with `country_code`, `sector`, `domain`, `industry`, and `own_company_ids`.
- A pack may define its own focus list and scoring adjustments for `policies/scoring-rubric.md`, as long as it does not change the core scoring procedure.
- Packs can be activated per `own_company_id`. See `knowledge/domains/README.md`.

Dimensions of this pack: `country_code: BD` · domains: maritime, defense, security · `own_company_ids`: not yet assigned.

## Scope

Initial focus domains in this starter pack selected by the owner on 2026-12-24:

1. **Bangladesh Navy / Maritime**
   - `ENT-BUY-BD-NAVY` — Bangladesh Navy
   - `ENT-BUY-BD-BCG` — Bangladesh Coast Guard
   - `ENT-BUY-BD-MOS` — Ministry of Shipping
2. **Bangladesh Government Ministries & Agencies**
   - `ENT-BUY-BD-MOD` — Ministry of Defence
   - `ENT-BUY-BD-MHA` — Ministry of Home Affairs
   - `ENT-BUY-BD-DGDP` — Directorate General of Defence Purchase
3. **Defense, Radar & Security Equipment**
   - `PRD-MAR-COASTAL-RADAR` — Coastal Surveillance Radar
   - `PRD-MAR-VTS` — Vessel Traffic Service
   - `PRD-SEC-BORDER-SURV` — Border Surveillance
   - `PRD-DEF-COMMS` — Defense Communications

## Research starting questions

Use these to guide research. Answers belong in the sections below, each with a source.

- Where does each buyer publish tenders, notices, and procurement plans? (official portals and websites only until verified)
- What procurement methods and document requirements apply to each buyer?
- Which product categories (`PRD-*`) has each buyer procured in recent years, and under which tender references?
- Which suppliers or local agents (`ENT-SUP-*`) have participated, and with what outcomes?
- What budget announcements, modernization plans, or policy documents signal upcoming demand?
- What compliance, registration, or eligibility requirements apply to bidders and suppliers?

## Provenance rules

- Tag every stored fact with its source (URL, email message ID, or document reference), `captured_at` date, and a tier:
  - `verified` — official source (buyer/ministry/government publication, signed document) or confirmed by the owner.
  - `reported` — reputable secondary source (news, industry publication) not yet confirmed officially.
  - `inferred` — analysis or model reasoning; never present as fact.
- Record `effective_date` when a fact was true, separately from `captured_at` when it was learned, so historical leadership, budgets, and prices are preserved rather than overwritten.
- Prefer the original source over summaries. If sources conflict, keep both and flag the conflict.
- Resolve organization and product names to canonical IDs; propose new aliases instead of duplicates.
- Do not store credentials, private correspondence beyond what is needed, or personal data unrelated to the business purpose.

## Buyers

_No sourced notes yet._

## Products & capabilities

_No sourced notes yet._

## Procurement channels & requirements

_No sourced notes yet._

## Suppliers & market participants

_No sourced notes yet._

## Demand signals

_No sourced notes yet._

## Open questions

- Which official sources should be added as overnight subscriptions in `catalog/subscriptions.yaml`?

## Glossary / domain of discourse

Terms and acronyms as used in this domain pack. Meanings are descriptive labels for the pack; sourced facts belong in the sections above.

| Term | Meaning in this pack |
|---|---|
| **MOD** | Ministry of Defence (`ENT-BUY-BD-MOD`) |
| **MOS** | Ministry of Shipping (`ENT-BUY-BD-MOS`) |
| **MHA** | Ministry of Home Affairs (`ENT-BUY-BD-MHA`) |
| **DGDP** | Directorate General of Defence Purchase (`ENT-BUY-BD-DGDP`), the defense procurement directorate |
| **Bangladesh Navy** | Naval buyer (`ENT-BUY-BD-NAVY`), under MOD |
| **Bangladesh Coast Guard** | Maritime law-enforcement buyer (`ENT-BUY-BD-BCG`) |
| **Tender evaluation committee** | A committee formed by a buyer or ministry to evaluate bids for a tender. It can be recorded as an organization with `org_type: committee` and `parent_org_id` pointing to the body that formed it. |
| **Tender / lot** | A published procurement request; a lot is a separately awarded part of a tender |
| **Local agent** | A local commercial representative of a foreign supplier or manufacturer in the buyer's country. Not an AI agent. |
| **OEM** | Original equipment manufacturer: the company that makes the equipment, as distinct from its local agent, distributor, or integrator |
| **Platform (hardware)** | In this pack, a ship, vehicle, or equipment platform. In the hub as a whole, "platform" usually means a software platform (see `policies/information-science.md`, section 19). |
