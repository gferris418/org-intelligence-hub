# Evaluations: External Verification & Reproducible Failure Replay

Validation comes from **outside the LLM**. An agent never grades its own high-stakes output.

## 4 Pillars of External Verification

1. **Deterministic schema checks** — `.github/workflows/validate.yml` (same checks as `scripts/validate.py`) parses every YAML and JSON file; checks that `telemetry/schema.json` and every schema in `schemas/` are valid JSON Schemas; validates `registry/*.yaml` against `schemas/`; validates decision records against `schemas/decision.schema.json`; checks canonical ID formats and `OWN-*` references in `registry/`; checks governance files and the `skills/<slug>/SKILL.md` layout; checks internal Markdown links and referenced repository paths; and scans for accidental secrets. Runs on every push and pull request.
2. **Reproducible failure replays** — every failure is saved as a replay case (below) so a fix can be re-run against the same inputs.
3. **Data lineage** — every stored fact keeps its source, `captured_at`, `effective_date`, and provenance tier; records link to canonical IDs and raw sources.
4. **Real business outcomes** — bid/no-bid decisions and win/loss results in `registers/decisions/` are compared with original scores to recalibrate `policies/scoring-rubric.md`.

## Trust Stack mapping

| Tier | Verified by |
|---|---|
| Trust in Information | Schema checks, ID format checks, provenance tiers, lineage |
| Trust in Intelligence | Rubric checks by an independent evaluator pass, failure replays, outcome comparison |
| Trust in Actions | Approval gates in `policies/security-approvals.md`, readiness gate (limit, undo path, human on call, business owner) |

## Replay case format

Store one folder per case: `evals/replays/<YYYY-MM-DD>-<short-name>/`

```
evals/replays/2026-01-01-example/
├── case.md        # what failed, expected behavior, linked run_id and canonical IDs
├── input.*        # the exact input (redact secrets and personal data)
├── context.md     # repo files/versions and state/current.md snapshot reference (commit SHA)
└── expected.md    # the correct output or decision
```

`case.md` frontmatter:

```yaml
run_id: ""
workflow: intake | knowledge | scoring | delivery | overnight_batch | other
worker: ""
commit_sha: ""
failure_type: grounding | classification | id_resolution | scoring | approval_violation | tool_error | other
status: open | fixed | wont_fix
```

## Replay procedure

1. When a run fails or produces a wrong result, record it in telemetry with `status` and `replay_ref`.
2. Save the replay case with the inputs and the commit SHA of the repo at the time.
3. After a fix (policy, skill, rubric, or code), re-run the case and record the result in `case.md`.
4. Keep fixed cases as a regression set.

## Lean metrics used in evaluation

Citation/provenance accuracy · task success rate on real cases · overnight batch error rate · free-tier quota and rate-limit hits · acceptance rate · human escalation rate · qualified opportunities surfaced early · weekly hours saved. Format: `telemetry/schema.json`.

No replay cases recorded yet.
