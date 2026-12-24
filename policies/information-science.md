# Policy: Information Science

How every email, tender, product note, web update, and document is classified, identified, and stored.

## 1. Classification dimensions

Classify every normalized item by:

| Dimension | Meaning | Example values |
|---|---|---|
| Domain | Broad subject area | maritime, defense, security, government procurement |
| Industry | Commercial sector | defense electronics, radar systems, communications |
| Sector | Buyer/market segment | navy, coast guard, border security, ministries |
| Format | Source type | email, tender_notice, tender_document, article, brochure, meeting_note, other |
| Geography | Country / region | BD |

Also link canonical entity IDs: buyers (`ENT-BUY-*`), suppliers (`ENT-SUP-*`), products (`PRD-*`), opportunities (`OPP-*`), projects (`PRJ-*`).

## 2. Canonical IDs and aliases

- One immutable canonical ID per entity.
- Variations (spellings, abbreviations, Bangla names, brand names) are aliases in `registry/`.
- Resolve names to IDs before storing. If unresolved, mark as `unresolved` and propose a match or new entry; never create silent duplicates.
- IDs are never reused or renamed. Merge duplicates by recording one as superseded, keeping its aliases.

## 3. Storage format

- Human-readable Markdown with YAML frontmatter for every intelligence note (`templates/intelligence-note.md`).
- Structured records in Neon (`db/neon-schema.sql`) for querying, scoring, and telemetry.
- Raw source files (PDFs, emails, brochures, contracts) stay where they live (e.g., M365 SharePoint/Outlook); notes link back to them. See `catalog/storage-routing.yaml`.

## 4. Provenance

Every stored fact records:
- `source`: URL, email message ID, or document reference.
- `captured_at`: when it was learned.
- `effective_date`: when it was/is true, if known.
- `provenance_tier`: `verified`, `reported`, or `inferred`.

Rules:
- Prefer original/official sources.
- Keep conflicting sources and flag the conflict.
- `inferred` content must be labeled as analysis.

## 5. Taxonomy maintenance

- Tag new items against `registry/products.yaml` and buyer focus domains.
- Periodically review `unclassified` items and propose new taxonomy branches to the owner; do not add branches without confirmation.

## 6. Versioning

- Do not overwrite historical facts (leadership, budgets, prices). Add a new version with its dates.
- Git history is the audit trail for Markdown; Neon tables keep `captured_at` for records.
