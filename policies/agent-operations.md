# Policy: Agent Operations

How agents run efficiently and safely: cost/speed practices, retrieval quality, and output checks. Domain-neutral and model-agnostic: names model **classes**, not specific providers, so any assistant can apply it.

## 1. Cost and speed practices (application level)

These four practices are controlled by how we build and prompt the system, not by model internals.

| Practice | How it applies here |
|---|---|
| **Model routing** | Use a fast/cheap model for classification, tagging, alias resolution, and extraction. Use a stronger model for opportunity scoring, multi-source synthesis, and AI CEO advisor recommendations. Route by task type; escalate to the stronger model when confidence is low. |
| **Prompt caching** | Keep stable content first and unchanged: `README.md` startup rules, policies, and persona instructions form a stable prefix. Put variable content (the request, retrieved records) after it, so providers that cache repeated prefixes can reuse it. Avoid reordering or rewriting stable policy text between runs. |
| **Context trimming** | Load only the active slice: the relevant `own_company_id`, `country_code`, and `domain` (plus `sector`/`industry` when useful). Load only the matching domain pack(s), registry entries, and records. Summarize long histories instead of loading them in full. |
| **Parallel tool calls** | Run independent reads (registry lookups, database queries, web searches) in parallel. Keep dependent steps sequential, especially anything that writes or needs approval. |

Model-internal optimizations (quantization, speculative decoding, batching, attention kernels) are the provider's responsibility and are not configured here.

## 2. Retrieval: hybrid search + reranker

1. **Filter by dimensions** first (`own_company_id`, `country_code`, `domain`) and canonical IDs.
2. **Hybrid search**: combine lexical search (PostgreSQL full-text, alias/trigram matching) with vector similarity (`pgvector`; see `db/README.md`).
3. **Reranker step (lightweight)**: re-order the top candidates before passing them to the answer step. Start with simple rules: exact canonical ID match first, then dimension match, then provenance tier (`verified` > `reported` > `inferred`), then recency (`captured_at`). A dedicated reranking model is optional later if result quality requires it.
4. Pass only the top reranked items, with their sources, to the answer step.

## 3. Output guardrails

Before replying or saving a draft, verify:

- **Canonical IDs**: every `OWN-*`, `ENT-BUY-*`, `ENT-SUP-*`, `PRD-*`, `OPP-*`, `PRJ-*`, `DEC-*` mentioned exists in the registry/registers and matches its ID format. Unknown IDs are flagged, not invented.
- **Citations**: every factual claim has a source and provenance tier; `inferred` content is labeled as analysis.
- **Dimensions**: the output is tagged with the active `own_company_id`, `country_code`, and `domain`, and does not mix companies unintentionally.
- **Decisions**: statements about why something was decided cite the decision ID, owner, evidence, and expiry when available.
- **Approvals**: no write or external action is presented as done unless it was approved.
- **Secrets**: no credentials or tokens appear in output.

If a check fails, fix it or state the gap explicitly.

## 4. Observability

- Log each run to telemetry (`telemetry/schema.json`), including failures and stalls.
- Save failures as replay cases (`evals/README.md`).
- Track the 8 lean metrics; avoid vanity counts.

## 5. Platform tiers

- Before proposing new tools or invoking platform features, check `catalog/platform-capabilities.yaml` (summary in `catalog/platforms.md`).
- Exhaust Free/Current-tier capabilities first.
- Never assume a paid-only feature is available on a free account.
- If a paid feature is genuinely needed, cite the exact `upgrade_triggers` entry for that platform and ask the owner. Purchases, plan changes, and enabling paid features always need owner approval (`policies/security-approvals.md`).
- Quotas change: if `verified_at` is old or a limit matters for a decision, re-check the official `source_url`.
