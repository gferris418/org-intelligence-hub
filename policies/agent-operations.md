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
   - **Merge with Reciprocal Rank Fusion (RRF):** rank candidates separately with full-text search (`tsvector`) and with `pgvector` cosine similarity, then combine by rank, not by raw score: `score(d) = sum over lists of 1 / (k + rank_in_list(d))`, with default `k = 60` (ranks start at 1). A document missing from a list adds nothing for that list. Pass the fused top candidates to the reranker in step 3.
   - **Language-aware full-text search:** choose the text search configuration from `intelligence_notes.language` (ISO 639-1). Use `english` for `en` (stemming helps English queries). Use `simple` for `bn` (Bangla), other languages, mixed-language text, and unknown language, so non-English terms and identifiers are not mangled by English stemming. Current generated `search_vector` columns use `simple`; apply the language-specific configuration at query time or when language-specific indexes are added.
   - **Optional document chunking (deferred):** long documents, such as long tender PDFs, can later be split into an `intelligence_note_chunks` table (`note_id`, `chunk_index`, `text`, `search_vector`, `embedding`, `page_ref`), searched per chunk and merged back to notes. Add it only once retrieval evaluations on long tender PDFs show that whole-note indexing falls short (see `db/README.md`).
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

## 6. People and roles

- Always resolve people to canonical `PER-*` IDs in `registry/people.yaml` before recording or citing them.
- Record roles and role transitions in `registry/party-roles.yaml` (`ROLE-*`). When a role changes, close the old role and add a new one; never create a duplicate person and never overwrite role history.
- Read signing authority, decision authority, and access from active roles scoped to the relevant `own_company_id`, and flag possible conflicts of interest when a person holds active or recent roles across counterparties (see `policies/master-entity-registry.md`).

## 7. Classification

- Tag `sector`, `domain`, and `industry` only with canonical slugs from `registry/taxonomy.yaml` (schema `schemas/taxonomy.schema.json`). Normalize aliases to their slug.
- **Never invent unapproved taxonomy slugs during intake.** If no approved term fits, use `unclassified` and record the free-text idea in `proposed_tags`.
- Record `classified_by` and `classification_confidence` when a classifier assigns labels, and set `needs_review: true` below the task's threshold.
- New taxonomy terms come only from periodic review of `unclassified` / `proposed_tags`, through a pull request with owner approval. See `policies/information-science.md`, section 13.

## 8. Deduplication and correction lineage

Before storing an intelligence note, check for existing notes in the same `own_company_ids` scope:
- Same `canonical_url` or same `content_hash` (SHA-256): exact duplicate. Do not store it again; log the duplicate (run log or telemetry) against the existing note.
- Near-duplicate (wire syndication, forwarded email, lightly edited repost): link it to the canonical copy with `duplicate_of` instead of storing an unlinked copy.
- Update, correction, or retraction: store a new note with `supersedes_note_id` and `correction_note`. Never overwrite the earlier note.
- Record metadata by subtype when available: `language`, `mime_type`, `page_count`, `content_hash`, `attachments`, `publisher`, `author`, `dateline`, `article_type`, `source_role`, `canonical_url`, `rights_status` (see `policies/information-science.md`, sections 14 and 15).

## 9. Relations

- Record relationships as semantic triples (subject -> predicate -> object) using only approved predicates from `registry/relations.yaml` (schema `schemas/relation.schema.json`).
- Normalize aliases to the canonical predicate and respect `allowed_subject_types` / `allowed_object_types`.
- Never invent a predicate; propose new predicates through a pull request with owner approval.

## 10. Cascading & Deductive Classification

Classify incoming items in stages, cheapest first, without losing relevant items. Domain-neutral.

| Stage | What runs | Handles |
|---|---|---|
| **Stage 0: deterministic rules** | Sender/domain allow and deny lists; tender-keyword and canonical ID patterns; exact duplicate checks on `canonical_url` / `content_hash` (section 8); taxonomy and relation alias normalization (`registry/taxonomy.yaml`, `registry/relations.yaml`) | Items that rules settle with certainty. Stage 0 may drop **only** unambiguous noise and exact duplicates. |
| **Stage 1: fast/cheap model** | Fast model class (section 1) | Items Stage 0 did not settle: relevance, dimension tags, entity links. |
| **Stage 2: strong model** | Strong model class | Ambiguous items (`needs_review: true`) and high-value items: tenders, bids, NDA/`Restricted` content, CEO advisor briefs. |

**Recall guard:**
- Anything uncertain escalates to the next stage rather than being dropped. When in doubt, keep the item and mark `needs_review: true`.
- Periodically audit a sample of Stage-0 drops against the tender/opportunity intake recall target (`>= 0.95`, `evals/README.md`). If a relevant tender was dropped, fix the Stage-0 rule and record the case as an eval replay.
- Log per-run counts in telemetry under `cascade_metrics`: `stage0_resolved`, `stage0_dropped`, `stage1_classified`, `stage2_escalated` (`telemetry/schema.json`).

**Deductive consistency rules:**
- **Infer ancestors, don't duplicate them:** when searching or rolling up, infer ancestor terms by following `broader_term` in `registry/taxonomy.yaml`. Store only the assigned term; do not add parent tags manually.
- **Flag contradictions for review** instead of silently changing records, for example:
  - a party role with `status: ended` and `is_current: true`;
  - a `deprecated` taxonomy slug assigned to a new record (use its `replaced_by` term, after review);
  - a child term assigned together with a conflicting sibling branch.
- Record flagged contradictions for review (`needs_review: true`) and let a person or the owner decide.

## 11. Ecosystem-only context (zero-vendor-memory rule)

- Do not rely on any AI assistant's built-in memory, chat history, saved preferences, or hidden system context as a source of truth.
- Every durable fact, rule, preference, active state, decision, entity, forecast, and handoff is stored in its canonical ecosystem location: this Git repository, the Neon database, SharePoint/Microsoft 365, or the secret vault. See the location map in `frameworks/context-and-memory.md`.
- If assistant memory conflicts with the ecosystem, the ecosystem wins. If a useful fact exists only in memory or chat, propose writing it to its canonical location.
- Any fresh model with no prior chat context must be able to boot from the repository (`prompts/bootstrap.md`) and work the same way.
- At session end, write back to `state/current.md`, `state/handoff-log.md`, and the relevant registers.

## 12. No Direct Line to Production Systems

- AI agents **read context, diagnose, and propose**. They have no direct line to production systems: they do not change production data, deploy, merge to `main`, send external messages, or activate decisions on their own.
- Agent output reaches production only through the Operations Layer: a reviewed branch and pull request, an approved task, or a decision approved by someone with authority (`policies/security-approvals.md`). The system that owns the data applies the change.
- **Genealogy logging:** every production change records who did what, when, and with what sign-off. For decisions, that is `owner`, `authority_limit`, `evidence`, `decided_on`, and, for a departure from a rule, `decision_type: exception` with `exception_reason`. Git history and pull-request reviews record repository changes.
- An exception without a recorded `exception_reason` and approver is incomplete; flag it rather than treating it as approved.
- Visual: `diagrams/posters/operations-layer.html`.
