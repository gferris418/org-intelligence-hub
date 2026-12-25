# Framework: Retrieval Protocol

version: 1.0

Fixed order for finding and grading evidence. Domain-neutral. Complements `policies/agent-operations.md` (sections 2, 8, 10) and `policies/information-science.md` (sections 5, 14, 15).

## Step 1: Canonical alias and entity lookup

- Resolve names to canonical IDs using `registry/` and aliases (`entity_aliases`). Normalize taxonomy aliases to canonical slugs (`registry/taxonomy.yaml`).
- Filter by the active dimension slice.

## Step 2: Repository knowledge, state, and registers

- Search `knowledge/` packs, `state/`, `registers/`, intelligence notes in the repository, and decisions.
- Record what was found and whether it is current or stale.

## Step 3: Neon hybrid search (when Neon is provisioned)

- Run full-text search (language-aware: `english` for `en`, `simple` otherwise) and `pgvector` similarity search separately, filtered by dimensions and canonical IDs.
- Merge the ranked lists with Reciprocal Rank Fusion: `score(d) = sum over lists of 1 / (k + rank(d))`, `k = 60`, ranks starting at 1. Helper: `scripts/score_forecast.py` (`rrf`).
- Apply the reranker step from `policies/agent-operations.md`.
- If Neon is not provisioned, skip this step and use repository files.

### Embedding metadata discipline

- Every row with a non-null `embedding` records `embedding_model` (the model identifier that produced the vector) and `embedding_dim` (its dimension), on `entities`, `opportunities`, and `intelligence_notes` (schema v12, `db/neon-schema.sql`).
- Compare vectors only when `embedding_model` and `embedding_dim` match the query embedding. Never mix vectors from different models or dimensions in one similarity search.
- When the embedding model changes, re-embed and update both metadata columns in the same write; treat rows with a different `embedding_model` as stale until re-embedded.
- Record the chosen model in `state/current.md` once selected. Do not store credentials or provider secrets with embedding metadata.

## Step 4: External gap search

- Only for facts that are missing or stale after steps 1-3, search public web sources, preferring official or original sources; use public X data only when it adds signal.
- If nothing reliable is found, say so. Never fill gaps from model memory or assistant memory.

## Step 5: Normalize, deduplicate, and grade

- Normalize URLs to `canonical_url` (lowercase scheme and host, remove default ports, tracking parameters such as `utm_*`, `fbclid`, `gclid`, and trailing slashes) and compute `content_hash` (SHA-256 of normalized text). Helper: `scripts/normalize_source.py`.
- Link duplicates with `duplicate_of`; link updates, corrections, and retractions with `supersedes_note_id`. Deduplication is scoped per `own_company_id`.
- Grade each fact with a provenance tier: `verified`, `reported`, or `inferred`. Record `rights_status` and `confidentiality_tier`.
- Log zero-hit queries for the retrieval improvement loop (`evals/README.md`).

## Contextual competency queries (PHA-92)

Use the four acceptance questions in information-science section 23.5. Resolve identity and concept scope, then retrieve structured typed assertions and revisions before text evidence. Filter jurisdiction, subject kind, actual post/mandate/function, valid date or interval and recorded-time cutoff; verify cited source and report freshness, ambiguity, conflicts and coverage. Text or vector relevance retrieves evidence, not proof of authority/current employment. Do not treat absent matches as negative facts. Until PHA-94/95 implements the typed query layer, explicitly report the missing relationship/evidence rather than simulate results from flat tags.
