# Current State

Last updated: 2026-12-25 05:50 UTC / 2026-12-25 11:50 UTC+6
Updated by: Grok (ISO 8000 quality alignment)
Paper definition version: v0.3

This file is a lean live snapshot. History lives in `state/handoff-log.md` and the Git log.

## Summary

`org-intelligence-hub` (private) is the model-agnostic policy and context hub for the AI Intelligence & Opportunity System (Paper Definition v0.3): multi-company, multi-country, multi-sector, domain-neutral. Two own-company identities are recorded in the canonical registry and seeded on live Neon. No opportunities, suppliers, projects, decisions or forecasts exist yet.

## Recent changes

- Branch `policy/iso-8000-quality`: strengthened `policies/data-governance.md` with explicit ISO 8000 quality dimensions and a lightweight verification-step mapping. Traceability dimension added. Structural enforcement remains via CI; outcome-based measurement awaits operational data.

## Active work

- Branch `policy/iso-8000-quality` proposes ISO 8000 alignment of the data quality framework.
- Bangladesh government domain pack and expanded buyer registry are on separate branches (not yet merged to main).
- CircleCI `validate-repository` is the routine check.
- Git-to-Neon production writes remain disabled pending an explicit DEC-*.

## Next steps

1. Owner review of the ISO 8000 quality mapping.
2. Land Bangladesh government domain pack and buyer-registry expansion when ready.
3. Begin recording real OPP-* pursuits after buyer verification.
