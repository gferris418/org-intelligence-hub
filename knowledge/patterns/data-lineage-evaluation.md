# Data Lineage Tools — Lightweight Evaluation

On-demand note. Not loaded at cold-start. Supports `policies/data-governance.md` lineage approach. Domain-neutral.

**Status:** Evaluation only. No tool is adopted. Introduction of any external lineage platform requires owner-approved decision (`DEC-*` with `decision_type: policy_change` or exception), impact analysis, and compatibility with Git source-of-truth and free-tier constraints.

Last reviewed: 2026-12-25.

## Current state in the hub

The repository implements **governance lineage**:
- Source-of-truth boundaries (`catalog/storage-routing.yaml`)
- Provenance tiers and source references
- Bitemporal history (valid time vs recorded time) with supersession
- Universal serial identifiers as durable joining keys
- Decision Ontology supersession links
- Stewardship metadata

It does **not** currently implement automated technical column-level or pipeline-execution lineage.

## Evaluation criteria for any future tool

| Criterion | Requirement |
|-----------|-------------|
| Open source / free-tier viable | Prefer Apache-2.0 or equivalent; no mandatory paid tier for core function |
| Git-native compatibility | Must not force dual-write or replace Git as sole authority for policies/registry |
| Neon / Postgres support | Ability to parse or observe Postgres SQL or schema |
| Lightweight operational cost | Suitable for single-owner, low-volume system; avoid heavy multi-service platforms |
| Additive | Can sit alongside existing provenance and bitemporal model |
| Column-level capability | Desirable but not mandatory at current scale |

## Candidate comparison (2026)

| Tool | Type | Strengths | Fit for this hub | Recommendation |
|------|------|-----------|------------------|----------------|
| **OpenLineage + Marquez** | Open standard + reference server | Vendor-neutral events; column facets; integrations for SQL, Airflow, dbt, Spark | Good if pipelines are added later. Marquez is relatively lightweight. | Preferred starting point if technical lineage is needed. |
| **OpenMetadata** | Open-source catalog | Column-level from SQL parsing + connectors; quality, glossary, ownership; accepts OpenLineage | Strong but heavier infrastructure (multiple services). | Consider only if catalog + lineage + quality are all required. |
| **DataHub Core** | Open-source catalog | Mature ingestion, column-level, OpenLineage support | Larger footprint; more suitable for multi-team scale. | Defer until volume or multi-user needs appear. |
| **SQLLineage** | Python SQL parser library | Lightweight extraction of table/column lineage from SQL | Easy to run ad-hoc or in CI against Neon schema/queries. | Useful for one-off analysis without a platform. |
| **Bruin (CLI)** | Pipeline tool with lineage from code | Column-level parsed from SQL/Python in Git | Fits Git-native style if transformations are adopted. | Optional if the hub later uses Bruin-style pipelines. |
| Commercial (Collibra, Atlan, etc.) | Enterprise platforms | Full governance + lineage | Overkill for current single-owner free-tier model. | Not recommended. |

## Suggested adoption path (if needed)

1. Strengthen existing governance lineage documentation and validation (no new tool).
2. If technical lineage becomes valuable, start with OpenLineage event emission from any new pipelines + a minimal Marquez instance, or use SQLLineage for static analysis.
3. Re-evaluate OpenMetadata only when the need for a searchable catalog exceeds the operational cost.
4. Record any adoption as an owner-approved decision with evidence and rollback plan.

## Related

- `policies/data-governance.md` (lineage approach section)
- `catalog/storage-routing.yaml` (source-of-truth)
- `policies/information-science.md` (provenance)
- `policies/forecasting-and-calibration.md` (bitemporal)
- `policies/identifier-governance.md` (universal IDs)
