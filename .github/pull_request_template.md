## Summary

<!-- What changed and why? -->

## Scope

- Branch prefix: feat/ | policy/ | registry/ | ops/
- Dimensions touched: `own_company_id` … · `country_code` … · `domain` …

## Checklist

- [ ] Dimensions scoped (`own_company_id`, `country_code`, `domain`) where records are added or changed
- [ ] Canonical IDs valid and resolved against `registry/` (no invented or duplicate IDs)
- [ ] Business Ontology fields present on registry objects (`version`, `steward`, `source_of_record`, `verified_at`)
- [ ] Decision Ontology fields present on decisions (`target_type`, `target_id`, `owner`, `authority_limit`, `state`, `supersedes_decision_id`, `evidence`, `review_date`, `expires_at`)
- [ ] No raw secrets, tokens, or connection strings (pointers only)
- [ ] `state/handoff-log.md` only appended to; `state/current.md` updated if state changed
- [ ] Skills follow `skills/<slug>/SKILL.md` with `name` and `description`
- [ ] CircleCI `validate-repository` CI green
