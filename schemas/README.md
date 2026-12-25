# JSON Schemas

Formal schemas used by CircleCI `.circleci/config.yml` through `scripts/validate.py` (and available to agents and tools) to check structured files deterministically.

| Schema | Validates |
|---|---|
| `company.schema.json` | `registry/companies.yaml` (own operating companies, `OWN-*`) |
| `entity.schema.json` | `registry/buyers.yaml`, `registry/suppliers.yaml`, `registry/products.yaml`, `registry/projects.yaml` |
| `decision.schema.json` | Decision Ontology frontmatter of `registers/decisions/DEC-*.md` |
| `person.schema.json` | `registry/people.yaml` (canonical person identities, `PER-*`) |
| `party-role.schema.json` | `registry/party-roles.yaml` (time-bounded party-role assignments, `ROLE-*`) |
| `taxonomy.schema.json` | `registry/taxonomy.yaml` (controlled vocabularies for sectors, domains, and industries) |
| `relation.schema.json` | `registry/relations.yaml` (controlled relation vocabulary: predicates for `entity_edges`) |
| `temporal-event.schema.json` | Bitemporal temporal events (`TEV-*`): valid time vs recorded time, append-only corrections via `supersedes_event_id` |
| `indicator.schema.json` | Bitemporal indicator observations (`OBS-*`), revisions via `supersedes_obs_id` |
| `forecast.schema.json` | Forecast records (`FCST-*`) with factor snapshot, resolution, error score, and factor attribution |
| `opportunity-award.schema.json` | Post-award records (`AWD-*`) for any tracked opportunity outcome; mirrors `opportunity_awards` (schema v10) |
| `capabilities.schema.json` | `catalog/capabilities.yaml` (Capability & Outcome Registry: components and end-to-end outcome routes) |
| `approval-record.schema.json` | Owner approval records bound to an exact action digest (PHA-58 / AUD-008) |
| `approval-audit.schema.json` | Append-only approval-gateway audit evidence records |
| `eval-fixture.schema.json` | Executable evaluation fixtures (`evals/cases/*/fixture.json`) |
| `eval-report.schema.json` | Structured evaluation report from `scripts/run_evals.py` |

All schemas use JSON Schema draft 2020-12. YAML dates are normalized to `YYYY-MM-DD` strings before validation.

Rules:
- Change a schema and the files it validates in the same pull request.
- `schemas/` is owned by the repository owner (see `.github/CODEOWNERS`).
