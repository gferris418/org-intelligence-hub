# Contributing (Humans and AI Agents)

This guide is for both human contributors and AI agents. Agents also follow `AGENTS.md`.

## Principles

- `main` is the shared source of truth. Keep it valid and reviewable.
- After the initial bootstrap, **never push directly to `main`**. Every change, by a human or an agent, goes through a branch and a pull request (PR).
- Small, focused changes are easier to review. One purpose per PR.

## Branch naming

| Prefix | Use for | Example |
|---|---|---|
| `feat/` | New skills, templates, workflows, capabilities | `feat/research-skill` |
| `policy/` | Changes to `policies/`, `AGENTS.md`, personas, approval rules | `policy/approval-limits` |
| `registry/` | Changes to `registry/` canonical IDs, aliases, companies | `registry/add-own-companies` |
| `ops/` | CI, schemas, database, telemetry, tooling | `ops/schema-validation` |

Add a short, descriptive slug. Optionally include the agent or person name: `registry/add-own-companies-grok`.

## Pull request workflow (concurrent edits)

1. Start from the latest `main`.
2. Create a branch with the right prefix.
3. Make the change. If you touch `state/current.md`, keep it accurate.
4. Run the validation checks locally (below).
5. Open a PR into `main` and complete `.github/pull_request_template.md`.
6. CircleCI `validate-repository` CI must be green.
7. Paths in `.github/CODEOWNERS` need review by the owner (`@gferris418`). On GitHub Free this review is requested by policy, not enforced by GitHub.
8. Before merging, update the branch with the latest `main` and resolve conflicts deliberately; never overwrite another contributor's changes blindly.
9. The owner merges. Agents do not merge their own PRs unless the owner explicitly says so.

If two agents or humans need the same file (especially `state/current.md`), coordinate in the PR description and rebase rather than racing on `main`.

## Append-only handoff log

- `state/handoff-log.md` is **append-only**. Add new entries at the bottom.
- Never edit, reorder, or delete earlier entries. To correct an earlier entry, append a correction entry that references it.
- `state/current.md` may be rewritten, but it must reflect the latest state after each handoff.

## Human approval boundaries

Follow `policies/security-approvals.md`. In short:
- Agents may read, draft, classify, score, and propose.
- Owner approval is required for registry ID changes, creating `OPP-*`/`PRJ-*` records, activating decisions, subscriptions, and policy/approval changes.
- External sends, contacting suppliers or buyers, publishing, deletion, and payments always require explicit human approval.
- Never commit raw secrets. Use credential pointers.

## Validation checks

Routine CI runs `.circleci/config.yml` on every push and pull request. `.github/workflows/validate.yml` remains available through manual `workflow_dispatch` only. To run the same core checks locally (requires Python 3 with `pyyaml`, `jsonschema`, and `rdflib`):

```bash
pip install --require-hashes -r requirements-dev.txt   # hash-pinned pyyaml, jsonschema, rdflib, and transitives
python scripts/validate.py
python -m unittest -v scripts/test_helpers.py scripts/test_identifiers.py scripts/test_standards.py scripts/test_approval_gateway.py scripts/test_evals.py
python scripts/run_evals.py --mode deterministic
python scripts/validate_ids.py check
```

The checks cover:
- YAML and JSON syntax
- JSON Schemas in `schemas/` are valid, and `registry/*.yaml` validates against them
- Canonical ID formats, `OWN-*` references, Business Ontology metadata, dimension tags
- Decision records in `registers/decisions/` validate against `schemas/decision.schema.json`
- Required governance files exist (`AGENTS.md`, `CONTRIBUTING.md`, `.github/CODEOWNERS`, `.github/pull_request_template.md`)
- Skills follow `skills/<slug>/SKILL.md` with `name` and `description`, and are at most 500 lines
- Internal Markdown links and referenced repository paths resolve
- Accidental secret scan (`scripts/validate.py` working tree; CircleCI also runs a checksum-verified full-history Gitleaks scan)
- Hash-pinned dependency install and CircleCI `pip-audit`
- `catalog/platform-capabilities.yaml` structure, required keys, `verified_at`, and `source_url`

## Schemas

Formal schemas live in `schemas/`:
- `company.schema.json` → `registry/companies.yaml`
- `entity.schema.json` → `registry/buyers.yaml`, `registry/suppliers.yaml`, `registry/products.yaml`, `registry/projects.yaml`
- `decision.schema.json` → Decision Ontology frontmatter in `registers/decisions/DEC-*.md`

Change a schema and the files it validates together, in the same PR.

## Governance on GitHub Free (private repository)

`org-intelligence-hub` is a **private repository on GitHub Free**. On this plan, GitHub does **not** enforce branch protection rules, rulesets, or blocking CODEOWNERS reviews for private repositories; that requires GitHub Pro (personal account) or a paid organization plan. `.github/CODEOWNERS` therefore records who should review which paths, but GitHub does not block a merge without that review.

Until then, governance rests on two free layers:
1. **Policy-enforced branch + pull request workflow** for all humans and agents: after the initial bootstrap, never push directly to `main`; work on a branch (`feat/`, `policy/`, `registry/`, `ops/`) and open a pull request (see the workflow above).
2. **Automated CircleCI `validate-repository` CI** (`.circleci/config.yml`) on every pull request and every push, including pushes to `main`. GitHub Actions `Validate repository` remains a manual fallback.

**Turning on hard protection later (GitHub Pro or paid org):** in the repository settings, add a branch protection rule or ruleset for `main` that requires a pull request before merging, requires the CircleCI `validate-repository` status check to pass, requires review from Code Owners, and blocks force pushes and deletions. Then update this section.

