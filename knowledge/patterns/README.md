# Intelligence & Database Patterns

Evaluated analytical and database concepts kept here so the architecture can use simple free-tier implementations now and graduate to heavier techniques only when data volume justifies it. Principle: start with plain SQL and LLM rules in Neon.

| # | Pattern | Where it applies | Start with (free tier) | Scale-up path |
|---|---|---|---|---|
| 1 | **Demand hotspot detection** | Layer 3 — forecasting | Rolling 30- vs. 90-day SQL mention spikes per canonical `ENT-BUY-*` / `PRD-*` | DBSCAN density clustering over embeddings once the corpus exceeds ~500 records |
| 2 | **Taxonomy & hierarchy discovery** | Layers 1 & 3 — information science | LLM tagging against `registry/products.yaml` plus periodic review of unclassified items to propose new branches | Hierarchical clustering on document embeddings to surface emerging sub-sectors |
| 3 | **Anomaly & drift alerts** | Layers 3 & 4 — pricing & telemetry | SQL median/threshold rules (e.g., quote notably off history, or an overnight sync that ingests 0 items) | Isolation Forest across multi-variable quote, tender, and telemetry metrics |
| 4 | **Knowledge graph edges** | Database | Explicit edge table (`entity_edges`) linking own companies ↔ buyers ↔ organizations ↔ past opportunities ↔ suppliers ↔ products | Multi-hop relationship queries so agents trace past winners without guessing |
| 5 | **Bi-temporal fact versioning** | Database & Markdown | Store both `effective_date` (when true) and `captured_at` (when learned) on key records | Preserves historical leadership, budgets, and pricing instead of overwriting |
| 6 | **Hybrid search (lexical + vector)** | Database retrieval | PostgreSQL full-text + canonical ID filters + `pgvector` Flat exact search (up to ~20k rows) | Add HNSW index only past ~50k rows; skip IVF-PQ and DiskANN |
| 7 | **Provenance & confidence tiers** | Knowledge grounding | Tag every stored fact with source URL/email ID and tier (`verified`, `reported`, `inferred`) | Stops assistants from treating rumors or speculation as confirmed specs |
| 8 | **Business decision & assumption logs** | Governance & AI CEO advisor | Log why each opportunity was pursued or skipped plus key assumptions in `registers/decisions/` | Prevents future agents from repeating dead ends and sharpens CEO advice |

## Considered and not adopted

- **PCA** — compressing features into hidden factors reduces transparency of opportunity scores; use the explicit weighted rubric instead.
- **K-Means** — requires a fixed number of clusters and pulls noise into clusters; use canonical registry + LLM tagging.
- **Autoencoders** — designed for high-volume continuous signal streams and need training; use schema validation and threshold alerts.

## Adding a pattern

Record: name, problem it solves, where it applies, free-tier start, scale-up trigger (data volume or failure observed), and evaluation result.
