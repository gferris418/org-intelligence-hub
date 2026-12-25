# Domain Packs

Domain packs hold grounded, sourced knowledge for a specific country, sector, domain, or industry. The core repository stays **domain-neutral**; packs plug in and out without changing core policies, skills, templates, or schema.

## Pack index

| Pack | Country | Domains | File | Status |
|---|---|---|---|---|
| `bd-maritime-gov` (starter) | BD | maritime, defense, security | `knowledge/domains/bangladesh-maritime-gov.md` | Starting notes only |
| `bd-government-structure` (starter) | BD | government, public-administration, procurement | `knowledge/domains/bangladesh-government-structure.md` | Hierarchy overview (2026-12-25) |

## Adding a pack

1. Create `knowledge/domains/<country_code>-<domain-slug>/README.md` (or a single `.md` file).
2. State its dimensions: `country_code`, `sector`, `domain`, `industry`, and the `own_company_ids` it applies to.
3. List focus buyers (`ENT-BUY-*`) and products (`PRD-*`) by canonical ID; add the entries to `registry/` with the same dimension tags.
4. Optionally define a pack focus list and scoring notes used by `policies/scoring-rubric.md`.
5. Follow the provenance rules: every fact has a source, `captured_at`, and a tier (`verified`, `reported`, `inferred`).
6. Add the pack to the index above (owner approval for activation).

## Using packs

Agents load only the packs matching the active `own_company_id`, `country_code`, and `domain` slice (see `policies/agent-operations.md`, context trimming).

Each pack document must declare its immutable native key on a line `Pack ID: ` followed by the key in backticks (see existing starter). Resolve through `domain-pack:<key>`; a folder README has its own logical UID, separate from its file UID. Never change or reuse the key merely because the display name changes.
