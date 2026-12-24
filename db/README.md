# Database: Neon (Serverless Postgres + pgvector)

Neon is the primary structured database. The repository (Markdown/YAML) stays the human-readable source of truth for policies and registry definitions; Neon holds structured, queryable records for search, scoring, relationships, and telemetry.

Neon was chosen by the owner as the primary structured database; provisioning is deferred until the owner is ready. Nothing here has been applied yet. The storage layer stays interoperable in principle: routing lives in `catalog/storage-routing.yaml`, and records are plain Markdown, YAML, JSON, and SQL.

## 1. Create the Neon project (free tier)

1. Sign in to Neon and create a new project (choose a region close to where most work runs).
2. Use a dedicated database for this system (e.g., the project's default database, or create one named for this hub).
3. Check Neon's current free-tier limits before relying on them; free-tier quota and rate-limit hits are a telemetry metric.
4. Copy the connection string from the Neon console. It is a **secret**.

## 2. Enable pgvector

`db/neon-schema.sql` runs:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
```

Neon supports `pgvector`; no separate install is needed. `pg_trgm` supports fuzzy alias matching.

## 3. Run the schema

```bash
psql "$DB_PRIMARY_URL" -f db/neon-schema.sql
```

The script is wrapped in a transaction and uses `IF NOT EXISTS`, so it is safe to re-run on a database created by this version. It defines the schema for a **new** database; if an older version was already applied, write a migration instead.

Tables:

| Table | Purpose |
|---|---|
| `own_companies` | Our operating companies (`OWN-*`) |
| `entities` | Business Ontology objects: buyers, suppliers, products, with dimension tags and object metadata |
| `entity_aliases` | Name variations and aliases |
| `entity_edges` | Relationships between objects (knowledge graph) |
| `opportunities` | `OPP-*` pursuit records |
| `projects` | `PRJ-*` won projects |
| `intelligence_notes` | Normalized emails, articles, tenders, documents; optional metadata subtypes, rights, source provenance, and deduplication/correction lineage (schema v7) |
| `decisions` | Decision Ontology records |
| `telemetry_runs` | Agent/automation run logs and lean metrics |
| `people` | Canonical person identities (`PER-*`), Party-Role pattern |
| `party_roles` | Time-bounded, many-to-many role assignments (`ROLE-*`) linking people or organizations to target organizations |

Dimension columns across tables: `own_company_id` (or `own_company_ids`), `country_code`, `sector`, `domain`, `industry`.

## 4. Store the connection string securely

- GitHub Actions: add a repository secret named `DB_PRIMARY_URL` (Settings → Secrets and variables → Actions).
- Local machine: put `DB_PRIMARY_URL=...` in a local `.env` file that is git-ignored.
- Never commit the connection string, paste it into Markdown, or print it in logs. `catalog/storage-routing.yaml` refers to it only as `env:DB_PRIMARY_URL`.

## 5. Vector search: Flat now, HNSW later

- Embedding columns use `vector` without a fixed dimension until the embedding model is chosen.
- **Up to ~20k rows:** no vector index. Use **Flat exact search** (sequential scan with `ORDER BY embedding <=> $1`). It is exact and simple.
- **Past ~50k rows:** fix the dimension (`ALTER COLUMN ... TYPE vector(N)`) and add an **HNSW** index.
- Between ~20k and ~50k rows, measure query time before adding an index.
- Skip IVF-PQ and DiskANN.
- Always combine vector search with dimension and canonical ID filters, full-text search, and the reranker step (`policies/agent-operations.md`).

## 6. Why PostgreSQL + `entity_edges` instead of a graph database

- Relationships (own companies ↔ buyers ↔ suppliers ↔ products ↔ opportunities ↔ projects ↔ decisions) are explicit rows in `entity_edges` with relation type, provenance, and validity dates.
- Multi-hop questions ("which suppliers won past opportunities with this buyer?") are answered with SQL joins or recursive CTEs.
- One database keeps relational records, full-text search, vectors, and graph edges together, with one set of credentials, backups, and free-tier limits.
- A separate Neo4j/GraphDB server would add another system to host, secure, sync, and pay for, without a clear benefit at this scale. Revisit only if relationship queries become too complex or slow in SQL.

## 7. Loading registry seed data (optional)

After the schema is applied, `registry/*.yaml` entries can be loaded into `own_companies`, `entities`, and `entity_aliases`. Define the sync direction (YAML → Neon or Neon → YAML) before automating it; until then, YAML remains the human-readable registry.

## 8. Hybrid search: RRF, language-aware full-text search, and chunking

- **Indexes today:** generated `tsvector` columns with GIN indexes (full-text), trigram indexes (aliases and names), and `pgvector` `embedding` columns (semantic similarity). Full-text columns are generated with the `simple` configuration.
- **Reciprocal Rank Fusion (RRF):** run full-text and vector searches separately, take the top candidates from each, and merge them by rank: `score(d) = sum over lists of 1 / (k + rank_in_list(d))`, default `k = 60`. RRF avoids comparing `ts_rank` scores with cosine distances, which are on different scales. Then apply the reranker (`policies/agent-operations.md`, section 2).
- **Language-aware full-text search:** use `intelligence_notes.language`. For `en`, use `to_tsvector('english', ...)` / `websearch_to_tsquery('english', ...)` so words are stemmed. For `bn` (Bangla), other languages, mixed text, or unknown language, use `simple`. Changing a generated column's configuration needs a migration; until then, language-specific matching can use query-time expressions.
- **Optional document chunking (deferred schema extension):** `intelligence_note_chunks` with `note_id`, `chunk_index`, `text`, `search_vector`, `embedding`, and `page_ref`. Chunks let long tender PDFs match on the relevant passage and cite the page. Add this table only once retrieval evaluations on long tender PDFs show that whole-note indexing falls short.
- **Currency:** `opportunities.currency` must be an ISO 4217 code (`^[A-Z]{3}$`) or null (schema v8).

## 9. Relation vocabulary

- `entity_edges.relation` holds a predicate from the controlled vocabulary `registry/relations.yaml` (schema `schemas/relation.schema.json`), read as subject (`from_id`) -> predicate (`relation`) -> object (`to_id`).
- Use only approved predicates; propose new ones through a pull request. The database does not yet enforce the vocabulary with a constraint; CI validates the vocabulary file itself.
