# Policy: Information Science

How every email, tender, product note, web update, and document is classified, identified, and stored. This policy is domain-neutral: it applies to every operating company, country, sector, domain, and industry.

## 1. Classification dimensions

Classify every normalized item by these first-class tags:

| Dimension | Meaning | Value format |
|---|---|---|
| `own_company_id` | Our operating company the item relates to (`registry/companies.yaml`) | `OWN-<COUNTRY>-<SLUG>`, or a list when it relates to several |
| `country_code` | Country the item concerns | ISO 3166-1 alpha-2 |
| `domain` | Broad subject area | Short label defined in the relevant domain pack |
| `industry` | Commercial industry | Short label |
| `sector` | Buyer or market segment | Short label |
| Format | Source type | email, tender_notice, tender_document, article, brochure, meeting_note, contract, other |

Also link canonical entity IDs: own companies (`OWN-*`), buyers (`ENT-BUY-*`), suppliers (`ENT-SUP-*`), products (`PRD-*`), opportunities (`OPP-*`), projects (`PRJ-*`).

If a dimension is unknown, record it as `unknown` rather than guessing. Domain packs (`knowledge/domains/`) may define the allowed labels for their scope.

## 2. Canonical IDs and aliases

- One immutable canonical ID per object.
- Variations (spellings, abbreviations, local-language names, brand names) are aliases in `registry/`.
- Resolve names to IDs before storing. If unresolved, mark as `unresolved` and propose a match or new entry; never create silent duplicates.
- IDs are never reused or renamed. Merge duplicates by recording one as superseded, keeping its aliases.

## 3. Business Ontology object metadata

Every registry object carries:
- `version` — version of the object's definition; increment when the definition changes.
- `steward` — the person or role accountable for the object being correct.
- `source_of_record` — the system or document that is authoritative for the object.
- `verified_at` — date the object was last verified, or null.

## 4. Storage format

- Human-readable Markdown with YAML frontmatter for every intelligence note (`templates/intelligence-note.md`).
- Structured records in Neon (`db/neon-schema.sql`) for querying, scoring, and telemetry.
- Raw source files (PDFs, emails, brochures, contracts) stay where they live (e.g., M365 SharePoint/Outlook); notes link back to them. See `catalog/storage-routing.yaml`.

## 5. Provenance

Every stored fact records:
- `source`: URL, email message ID, or document reference.
- `captured_at`: when it was learned.
- `effective_date`: when it was/is true, if known.
- `provenance_tier`: `verified`, `reported`, or `inferred`.

Rules:
- Prefer original/official sources.
- Keep conflicting sources and flag the conflict.
- `inferred` content must be labeled as analysis.

## 6. Taxonomy maintenance

- Tag new items against `registry/products.yaml`, `registry/buyers.yaml`, and the relevant domain pack.
- Periodically review `unclassified` items and propose new taxonomy branches or domain packs to the owner; do not add branches without confirmation.

## 7. Versioning

- Do not overwrite historical facts (leadership, budgets, prices). Add a new version with its dates.
- Git history is the audit trail for Markdown; Neon tables keep `captured_at` for records.
