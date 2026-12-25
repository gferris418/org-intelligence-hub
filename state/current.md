# Current State

Last updated: 2026-12-25 05:52 UTC / 2026-12-25 11:52 UTC+6
Updated by: Grok (data lineage evaluation refresh)
Paper definition version: v0.3

This file is a lean live snapshot. History lives in `state/handoff-log.md` and the Git log.

## Summary

`org-intelligence-hub` (private) is the model-agnostic policy and context hub for the AI Intelligence & Opportunity System (Paper Definition v0.3): multi-company, multi-country, multi-sector, domain-neutral. Two own-company identities are recorded in the canonical registry and seeded on live Neon. No opportunities, suppliers, projects, decisions or forecasts exist yet.

## Recent changes

- Branch `knowledge/lineage-refresh-2026`: refreshed `knowledge/patterns/data-lineage-evaluation.md` with 2026 landscape notes (OpenLineage dominance, OpenMetadata momentum, DataHub and Marquez status). Recommendation unchanged: no tool adopted; OpenLineage + Marquez or SQLLineage remain preferred starting points if technical lineage is later needed.

## Active work

- Branch `knowledge/lineage-refresh-2026` proposes the refreshed lineage evaluation note.
- Bangladesh government domain pack and expanded buyer registry remain on separate branches.
- CircleCI `validate-repository` is the routine check.
- Git-to-Neon production writes remain disabled pending an explicit DEC-*.

## Next steps

1. Owner review of the refreshed lineage evaluation.
2. Land Bangladesh government domain pack and buyer-registry expansion when ready.
3. Begin recording real OPP-* pursuits after buyer verification.
