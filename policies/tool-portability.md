# Policy: Tool Portability (Ports and Adapters)

On-demand policy. It is **not** loaded at cold-start boot. It lets any tool or application be replaced at any time without breaking ongoing work. Domain-neutral: applies to every operating company, country, sector, and domain. Storage locations and credential pointers stay in `catalog/storage-routing.yaml`; the adapter switchboard is `catalog/port-adapters.yaml`; the swap procedure is `skills/swap-tool/SKILL.md`.

## 1. Architecture: hexagonal ports and adapters

- The core is vendor-neutral: canonical IDs, registers (`OPP-*`, `PRJ-*`, `DEC-*`, `LL-*`, `FCST-*`), registries (`ENT-*`, `OWN-*`, `PER-*`), policies, schemas, skills, and evaluation cases.
- Each external capability is a **port** (`PORT-*`). A vendor product that provides the capability is an **adapter**.
- Skills, policies, and registers refer to ports, not vendors. Adapters plug into ports and can be swapped behind them.
- No ongoing deal (`OPP-*`), project (`PRJ-*`), decision (`DEC-*`), entity (`ENT-*`), or skill may break when a vendor tool is replaced.

## 2. Eleven canonical capability ports

| Port | Capability |
|---|---|
| `PORT-REPO` | Policy, schema, and register Git version control |
| `PORT-DB` | Structured SQL, vector search, and bitemporal analytics |
| `PORT-FILES` | Heavy working documents, PDFs, Office files, drawings, NDAs |
| `PORT-TASKS` | Staff task tracking and milestones mirror |
| `PORT-CRM` | External commercial and pipeline mirror |
| `PORT-EMAIL` | Corporate email and overnight ingestion source |
| `PORT-CHAT` | Internal team messaging and notifications |
| `PORT-WORKFLOW` | Event/webhook and scheduled automation glue |
| `PORT-SECRETS` | Credential and environment-secret vault |
| `PORT-COMPUTE` | Serverless or ephemeral compute, CI, and agent sandboxes |
| `PORT-VISUALIZE` | Local zero-runtime Markdown, graph, and diagram viewer |

## 3. Five anti-lock-in invariants

1. **Canonical IDs only as primary keys.** Vendor IDs (Linear issue IDs, HubSpot deal IDs, SharePoint item IDs, Neon UUIDs) live **only** inside `external_refs: { <adapter>: <id> }` and never as primary keys or cross-record foreign keys. Cross-record links use canonical IDs (`OPP-*`, `PRJ-*`, `DEC-*`, `ENT-*`, `OWN-*`, `PER-*`).
2. **Open-standard portability formats.** Every port must export cleanly into a vendor-neutral open format: Markdown with YAML frontmatter, ANSI SQL / `pg_dump`, JSON/YAML/CSV, `.eml`/`.mbox`, or a standard POSIX folder tree.
3. **Single switchboard.** Skills, policies, and registers target `PORT-*` capabilities. Changing a vendor edits only `catalog/port-adapters.yaml`, `catalog/storage-routing.yaml`, and vault secret pointers, plus `catalog/platform-integrations.yaml` where an integration edge names the adapter. Zero edits to active `OPP-*` / `PRJ-*` work.
4. **No vendor-proprietary business logic.** Scoring rubrics, approval rules, taxonomy, and evaluation cases stay in plain Git files and standard-library Python scripts (`scripts/`), never trapped inside a vendor's SaaS workflow builder.
5. **Zero-downtime Strangler-Fig swap protocol.** Every replacement follows: Freeze & Snapshot → Shadow-Provision → Dual-Write & Parity Verify → Atomic Pointer Flip → Cooldown & Decommission (14–30 day read-only rollback window).

## 4. Vendor-neutral file pointers

- `file_store_uri` points to the record's folder behind `PORT-FILES`, independent of the current adapter.
- `sharepoint_folder` remains a backward-compatible alias while SharePoint is the active `PORT-FILES` adapter. If both are present and differ, `file_store_uri` wins.

## 5. Governance

- A swap is proposed by agents and approved by the Owner & Managing Director through a pull request.
- Record each completed swap as a `DEC-*` decision and capture lessons in an `LL-*` record.
- Standby adapters are candidates, not adoptions. Adopting one follows `frameworks/platform-assessment.md` and owner approval.
