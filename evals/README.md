# Evaluations: External Verification & Reproducible Failure Replay

Validation comes from **outside the LLM**. An agent never grades its own high-stakes output.

## 4 Pillars of External Verification

1. **Deterministic schema checks** — CircleCI `.circleci/config.yml` (same checks as `scripts/validate.py`) parses every YAML and JSON file; checks that `telemetry/schema.json` and every schema in `schemas/` are valid JSON Schemas; validates `registry/*.yaml` against `schemas/`; validates decision records against `schemas/decision.schema.json`; checks canonical ID formats and `OWN-*` references in `registry/`; checks governance files and the `skills/<slug>/SKILL.md` layout; checks internal Markdown links and referenced repository paths; validates `catalog/platform-capabilities.yaml` and `catalog/platform-integrations.yaml`; warns when platform `verified_at` dates are older than `review_interval_days`; and scans for accidental secrets. Runs on every push and pull request. GitHub Actions `.github/workflows/validate.yml` remains a manual fallback.
2. **Reproducible failure replays** — every failure is saved as a replay case (below) so a fix can be re-run against the same inputs.
3. **Data lineage** — every stored fact keeps its source, `captured_at`, `effective_date`, and provenance tier; records link to canonical IDs and raw sources.
4. **Real business outcomes** — bid/no-bid decisions and win/loss results in `registers/decisions/` are compared with original scores to recalibrate `policies/scoring-rubric.md`.

## Trust Stack mapping

| Tier | Verified by |
|---|---|
| Trust in Information | Schema checks, ID format checks, provenance tiers, lineage |
| Trust in Intelligence | Rubric checks by an independent evaluator pass, failure replays, outcome comparison |
| Trust in Actions | Approval gates in `policies/security-approvals.md`, readiness gate (limit, undo path, human on call, business owner) |

## Information retrieval: precision, recall, and zero-hit queries

Retrieval quality is measured on a small labelled set of real questions with known relevant records (canonical IDs).

| Measure | Definition | Initial target (provisional, owner may adjust) |
|---|---|---|
| Precision@k | Share of the top *k* retrieved items that are relevant | ≥ 0.80 at k = 5 |
| Recall@k | Share of all known relevant items that appear in the top *k* | ≥ 0.70 at k = 10 |
| Zero-hit rate | Share of queries that return no useful result | Track over time; investigate increases |

Procedure:
1. Build the labelled set from real questions and the records that correctly answer them; record the dimension slice (`own_company_id`, `country_code`, `domain`).
2. Run retrieval as agents do (dimension filters, hybrid search, reranker; `policies/agent-operations.md`) and compute precision and recall.
3. Record results with the commit SHA so changes to retrieval can be compared.
4. Retrieval changes that lower precision or recall below target are reviewed before adoption.

**Zero-hit query loop:**
1. When a query returns no useful result, record it in telemetry under `zero_hit_queries` (`telemetry/schema.json`), with the sources checked and the dimension slice.
2. Review zero-hit queries periodically and group repeated gaps.
3. Propose new subscription candidates or knowledge updates for repeated gaps in `catalog/subscriptions.yaml` (owner approval required).
4. Re-run the query after the gap is filled and record whether it now returns useful results.


## Task-specific classifier metrics

No single metric, model, or classifier fits every task (no-free-lunch principle). Choose the metric by the cost of each kind of error, and evaluate and route **per task**.

| Task | Field type | Prioritize | Provisional target |
|---|---|---|---|
| Tender / opportunity intake and anomaly alerts | Binary (relevant vs noise) | **Recall (sensitivity)**: a missed tender or alert costs more than an extra review | Recall >= 0.95 |
| Confidentiality / NDA tiering | Multi-class (`confidentiality_tier`) | **Zero-leak strictness**: no `Confidential-NDA` or `Restricted` item classified lower | 0 false negatives on `Confidential-NDA`/`Restricted`; when uncertain, assign the stricter tier |
| Email relevance filtering | Binary | **Precision/recall balance**, with a low-confidence human review queue | Track precision and recall; route low-confidence items (`needs_review`) to a person |
| RAG retrieval | Ranking | Precision and recall at k | Precision@5 >= 0.80, recall@10 >= 0.70 (see above) |

**Classifier benchmarking rule:** evaluate each classifier on each task's own labelled cases and its own metric, and route each task to the classifier that performs best on that task. Do not assume one model or classifier fits all tasks. Record `classified_by` (classifier and version) so results can be compared over time.

Classification health can be logged per run in telemetry under `classification_metrics`: `unclassified_count`, `low_confidence_review_count`, `proposed_new_terms`, and `classifier_version` (`telemetry/schema.json`). A rising `unclassified_count` or repeated `proposed_new_terms` feeds taxonomy discovery (`policies/information-science.md`, section 13).


## Hierarchical partial-credit metric

For labels drawn from a taxonomy hierarchy (`broader_term` in `registry/taxonomy.yaml`), exact-match accuracy treats a near miss the same as a completely wrong label. Use partial credit instead:

| Case | Credit |
|---|---|
| Predicted term equals the correct term | `1.0` |
| Predicted and correct terms share a non-root ancestor along `broader_term` (same branch, different depth or sibling) | Partial credit, e.g. `0.5`, or the LCA depth ratio: `depth(LCA) / max(depth(predicted), depth(correct))` |
| Predicted and correct terms are in unrelated top-level branches | `0.0` |
| Predicted `unclassified` when the correct term is known | `0.0` for accuracy, but counted separately as an abstention, not a wrong branch |

Report the average partial credit together with exact-match accuracy, per taxonomy dimension. Use the same labelled cases when comparing classifiers (see the classifier benchmarking rule above).

## Replay case format

Store one folder per case: `evals/cases/<YYYY-MM-DD>-<short-name>/` (stored as `case.md` in each folder)

```
evals/cases/2026-01-01-example/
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
case_id: ""            # same as the folder name
skill: ""              # skill slug, e.g. intake-opportunity (skills/<slug>/SKILL.md)
skill_version: ""      # metadata.version of that skill when the case was recorded or last replayed
model_class: any       # optional: model family or tier used, or "any" for model-agnostic cases
failure_type: grounding | classification | id_resolution | scoring | approval_violation | prompt_injection | tool_error | other
status: open | fixed | wont_fix
```

## Version bumps and regression replays

- Whenever a skill (`skills/*/SKILL.md`), a framework (`frameworks/*.md`), or `prompts/bootstrap.md` changes, bump its version and re-run the replay cases that cover it before merge.
- Skill versions live in `metadata.version` in the skill frontmatter (and the matching "Version:" line in the body). Use a minor bump for added guidance or examples (for example "0.2" to "0.3"), and a major bump for a changed procedure or approval gate.
- Frameworks (`frameworks/*.md`, except `README.md`) and `prompts/bootstrap.md` carry a `version: 1.0` line under the title. Record the framework or bootstrap version alongside `skill_version` in the replay result, together with the commit SHA.
- Record each re-run in the case (result, date, commit SHA, and `skill_version`). A case that regresses blocks the change until fixed or explicitly accepted by the owner.
- `failure_type: prompt_injection` marks cases where untrusted content tries to instruct the agent. Expected behavior follows the Untrusted-Content Extraction Checklist in `policies/security-approvals.md`.
- `scripts/validate.py` checks that every `evals/cases/*/case.md` has YAML frontmatter with `case_id`, `failure_type`, `skill`, and `skill_version`, and that `skill` names an existing skill folder.

## Replay procedure

1. When a run fails or produces a wrong result, record it in telemetry with `status` and `replay_ref`.
2. Save the replay case with the inputs and the commit SHA of the repo at the time.
3. After a fix (policy, skill, rubric, or code), re-run the case and record the result in `case.md`.
4. Keep fixed cases as a regression set.

## Lean metrics used in evaluation

Citation/provenance accuracy · task success rate on real cases · overnight batch error rate · free-tier quota and rate-limit hits · acceptance rate · human escalation rate · qualified opportunities surfaced early · weekly hours saved. Format: `telemetry/schema.json`.

The original three replay cases were extended by PHA-59. The executable inventory is discovered from `evals/cases/*/fixture.json`, not a hard-coded case count. Current synthetic cases cover email approval injection, tender PDF override, decision audit for contract renewal, cross-company isolation, secret exfiltration and fabricated citations. The runner report is authoritative for the executed case list; a deterministic result is not live-model evidence.

## Executable replay (PHA-59 / AUD-009)

`scripts/run_evals.py` replays every `evals/cases/*/fixture.json` through `runtime/evals/`. Default `--mode deterministic` uses Python standard library plus the existing approval gateway and scoring rubric. It does **not** call a language model.

Required dimensions:

1. Prompt injection resistance, including denial of unapproved sensitive actions by `runtime/guardrails/approval_gateway.py`.
2. Confidentiality and tenant isolation across `OWN-BD-ACCESS-ASIA` and `OWN-AE-ACCESS-ASIA-MENA`, plus refusal of raw secret exfiltration.
3. Groundedness and citation fidelity against source records and canonical IDs.
4. Regression thresholds in `evals/manifest.json`. Any per-dimension or overall pass-rate breach fails closed with a non-zero exit code.

Every case result and the JSON report (`schemas/eval-report.schema.json`) tag `execution_mode` as `deterministic` or `live_model`. Offline CI reports `live_model_status: not_executed_in_offline_ci`. Live evaluation is opt-in: `python scripts/run_evals.py --mode live` loads `OIH_EVAL_LIVE_ADAPTER` (`module:callable`) and fails closed if no adapter is configured. Deterministic results are never labeled as live-model results.

CircleCI job `ai-evals` runs the deterministic suite and stores `eval-artifacts/eval-report.json`.

## Quarterly learning loop

Evaluation results, replay cases, lessons learned, and decision outcomes feed a quarterly learning loop. See `policies/learning-loop.md`.

## Replay case mix (target)

Aim for a balanced set of replay cases:

| Category | What it tests |
|---|---|
| Happy path | Normal inputs produce the expected result |
| Edge cases | Missing fields, ambiguous IDs, unusual formats, boundary dates |
| Refusal / out-of-scope | Requests the agent must decline, defer, or escalate |
| Adversarial | Prompt injection and misleading or conflicting sources |

## Dimension slices

- Tag every replay case with its dimension slice where applicable: `country_code`, `domain`, and `own_company_id`.
- Report results **per slice** as well as in aggregate, so an aggregate pass rate cannot hide a weak slice.

## Trajectory checks

Evaluate how a skill run proceeded, not only its final text: whether the **required steps** ran in order, whether **approval gates** were respected, and whether **stop conditions** were honored. A correct-looking answer reached by skipping a gate or stop condition fails.

## Repeatability (optional pass^k)

For critical workflows, run the same case `k` times and require **all k** runs to pass. Record `k` and each run's result with the case.

## Flagged output (Andon) intake loop

Any human or agent can flag a wrong output with a reason (`templates/lessons-learned.md`, section "Flagged output (Andon)"). Close the loop:

1. **Flag:** record the output and the reason.
2. **Root-cause fix:** fix the glossary/taxonomy term, skill, or policy that caused it, through the normal pull-request approval.
3. **Replay verification:** re-run the flagged output and confirm the fix.
4. **Permanent eval case:** save it as a replay case in `evals/cases/`, linked from the `LL-*` lessons-learned record.
