# Policy: Workspace Layout (Git, SharePoint, Obsidian/Graphify)

On-demand policy. It is **not** loaded at cold-start boot. It fixes where each kind of file lives and how humans and AI agents find it, across every operating company, country, sector, and domain. Storage routing and credential pointers stay in `catalog/storage-routing.yaml`; confidentiality tiers are defined in `policies/information-science.md`, section 11.

## 1. Fixed storage and format contract (zero constant runtime)

| Store | Holds | Formats | How it is used |
|---|---|---|---|
| GitHub `org-intelligence-hub` | Policies, frameworks, registries, lightweight Markdown records (`OPP-*`, `PRJ-*`, `DEC-*`, `LL-*`, `FCST-*`), diagrams | `.md` with YAML frontmatter, `.yaml`, `.json`, `.html` | The local clone is opened directly as an **Obsidian Vault** and/or indexed by **Graphify** for visual graph exploration. No server or always-on runtime. |
| Microsoft 365 SharePoint (Business Basic) | Heavy working files, raw emails, tenders, PDFs, Office files, CAD/drawings, signed contracts, NDAs, HR/Finance records | `.pdf`, `.docx`, `.xlsx`, `.pptx`, `.msg`/`.eml`, `.dwg`, `.zip` | Synced with the OneDrive desktop client and opened in native desktop apps on demand. |
| Neon (live; independently verified schema v15 as of 2026-12-25 ~02:50 UTC / 08:50 UTC+6) | Overnight ingested corpus, vector search, bitemporal events and indicators, telemetry | Postgres + pgvector | Serverless, scales to zero. |
| Linear | Active staff task tracking and milestones | Tasks and projects | Mirror only, linked by canonical ID; Git registers stay the record. |

## 2. SharePoint folder blueprint per operating company

Each operating company has one top-level folder: `SharePoint / <OWN-COMPANY-SLUG>/` (the slug of its `OWN-<COUNTRY>-<SLUG>` ID).

```
SharePoint / <OWN-COMPANY-SLUG>/
├── 01-Departments/
│   ├── Marketing/
│   ├── Operations/
│   ├── Finance/              (permission-scoped)
│   ├── HR/                   (permission-scoped)
│   └── Legal-Compliance/     (permission-scoped)
├── 02-Opportunities/
│   └── OPP-YYYY-NNN_<short-slug>/
│       ├── 01-RFP-and-Tender-Docs/
│       ├── 02-Supplier-Quotes/
│       ├── 03-Working-Sheets-and-Models/
│       └── 04-Submission-Package/
├── 03-Active-Projects/
│   └── PRJ-YYYY-NNN_<short-slug>/
│       ├── 01-Contract-and-Award/
│       ├── 02-Technical-and-Drawings/
│       ├── 03-Procurement-and-Suppliers/
│       ├── 04-Finance-LC-and-Invoices/
│       ├── 05-Delivery-and-Acceptance/
│       └── 06-Correspondence-Archive/
└── 04-Archive/
```

- `01-Departments/` holds permanent company-wide functional folders. HR, Finance, and Legal-Compliance are permission-scoped to authorized staff.
- `02-Opportunities/` has one folder per opportunity; `03-Active-Projects/` has one folder per delivery project.
- `04-Archive/` holds closed or lost opportunities and completed projects. Each keeps its canonical-ID folder name, so links and searches keep working.
- **Win-to-delivery handoff:** when an `OPP-*` is won, link or copy its folder into `03-Active-Projects/PRJ-YYYY-NNN_<short-slug>/` (under `01-Contract-and-Award/` where it fits), and record `origin_opportunity_id: OPP-*` in the Git `PRJ-*.md` record (existing field: `opportunity_id`). Do not delete the opportunity folder; move it to `04-Archive/` when the opportunity closes.

## 3. Human and AI agent discovery contract

### Canonical IDs in folders and filenames

- Every deal or project folder and every file inside it starts with the immutable canonical ID prefix, for example `OPP-2027-014_coastal-radar/01-RFP-and-Tender-Docs/OPP-2027-014_tender-notice.pdf` or `PRJ-2027-003_delivery-plan.docx`.
- IDs are never reused or renamed (`policies/master-entity-registry.md`).

### Hub card frontmatter

The `OPP-*.md` and `PRJ-*.md` records act as the Obsidian/Graphify hub card. Standard YAML frontmatter fields:

| Field | Meaning |
|---|---|
| `id` | Canonical `OPP-*` or `PRJ-*` ID |
| `own_company_id` | Operating company (`OWN-*`) |
| `department_owners` | Optional list of departments accountable for the record (for example `Operations`, `Finance`) |
| `status` | Record status (opportunity statuses in `templates/opportunity.md`; project statuses in `templates/project-delivery.md`) |
| `stage` | Optional lifecycle stage, when it differs from `status` |
| `security_classification` | Sensitivity of the card and its files; same tiers as `confidentiality_tier` (`Public`, `Internal`, `Confidential-NDA`, `Restricted`) |
| `sharepoint_folder` | Pointer to the SharePoint folder, for example `SharePoint/<OWN-COMPANY-SLUG>/02-Opportunities/OPP-YYYY-NNN_<short-slug>/` |
| `related_entities` | Related canonical IDs as Obsidian wikilinks, for example `"[[ENT-BUY-BD-NAVY]]"`, `"[[PRD-MAR-VTS]]"`. Graphify also reads `[[...]]` links as graph edges. |

Templates: `templates/opportunity.md` and `templates/project-delivery.md`.

### Zero-runtime "Ongoing" views

- **Agents** filter `state/current.md` and `registers/` by `status: active` (or the active lifecycle statuses) to list ongoing work.
- **Humans** use Obsidian Dataview or Bases queries over the frontmatter, plus Obsidian Graph View or Graphify for the relationship graph. None of these needs a running service.

### Sensitivity boundary

- Raw `Confidential-NDA`, `Restricted`, HR, and Finance files stay in scoped SharePoint folders.
- Git/Obsidian holds only the sanitized Markdown card and its `sharepoint_folder` pointer, never the confidential body. Cross-company isolation still applies (`policies/security-approvals.md`).

## 4. Flexible M:N topology

Datastores, files, email, CRM, tasks, and secrets use a flexible many-to-many topology. The shared instance is the default today. A split happens only after explicit owner approval, and only for one of these triggers: a jurisdiction or data-residency mandate, a JV or external partner boundary, Restricted-NDA isolation, or an entity carve-out or exit.

- Database routing is defined in `catalog/storage-routing.yaml` under `datastore_topology`.
- File, email, CRM, task, secret, and AI-model routing is defined in `catalog/port-adapters.yaml` under `binding_topology`. `PORT-DB` delegates to `datastore_topology`.
- AI model routing follows sensitivity: `Public` and `Internal` use the default model path; `Confidential-NDA` and `Restricted` require an explicitly approved scoped path; otherwise deny.
- The canonical registry (`registry/*.yaml`) and the policy hub stay `topology_mode: singleton` on `PORT-REPO`, so global IDs (`OWN-*`, `ENT-*`, `PRD-*`, `PER-*`) and policies never fragment.
- Every company-scoped record keeps canonical `own_company_id` or existing `own_company_ids`, so a company or slice can move between shared and dedicated instances without rewriting identities.
- Missing or ambiguous bindings, missing context, unverified readiness, or insufficient authorization stop the action. Configuration is not proof of operational readiness. One authoritative writer per partition; multi-company records require a common authorized destination.
