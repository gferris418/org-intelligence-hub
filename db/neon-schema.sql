-- org-intelligence-hub: Neon (Serverless Postgres + pgvector) schema
-- Paper Definition v0.3. Apply to a fresh Neon database:
--   psql "$DB_PRIMARY_URL" -f db/neon-schema.sql
-- The connection string is a secret: keep it in GitHub Secrets / local .env only.
--
-- Conventions
--   * Canonical IDs are text primary keys (ENT-BUY-*, ENT-SUP-*, PRD-*, OPP-*, PRJ-*).
--   * provenance_tier: verified | reported | inferred
--   * Bi-temporal facts: effective_date (when true) vs captured_at (when learned).
--   * Embeddings: pgvector column without fixed dimension until the embedding
--     model is chosen. Flat exact search up to ~20k rows; add an HNSW index
--     only past ~50k rows (requires a fixed dimension, e.g. vector(N)).

BEGIN;

CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- ---------------------------------------------------------------------------
-- Canonical entities (buyers, ministries, suppliers, products)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS entities (
    id                text PRIMARY KEY,
    entity_type       text NOT NULL CHECK (entity_type IN ('buyer', 'supplier', 'product')),
    name              text NOT NULL,
    country           text,
    subtype           text,                 -- e.g., ministry, armed_force, manufacturer, domain category
    parent_id         text REFERENCES entities (id),
    focus_domains     text[] NOT NULL DEFAULT '{}',
    status            text NOT NULL DEFAULT 'seeded'
                      CHECK (status IN ('seeded', 'candidate', 'verified', 'inactive', 'superseded')),
    superseded_by     text REFERENCES entities (id),
    attributes        jsonb NOT NULL DEFAULT '{}'::jsonb,
    source            text,
    provenance_tier   text CHECK (provenance_tier IN ('verified', 'reported', 'inferred')),
    effective_date    date,
    captured_at       timestamptz NOT NULL DEFAULT now(),
    updated_at        timestamptz NOT NULL DEFAULT now(),
    search_vector     tsvector GENERATED ALWAYS AS (to_tsvector('simple', coalesce(name, ''))) STORED,
    embedding         vector,
    CONSTRAINT entities_id_format CHECK (
        (entity_type = 'buyer'    AND id ~ '^ENT-BUY-[A-Z]{2}-[A-Z0-9-]+$') OR
        (entity_type = 'supplier' AND id ~ '^ENT-SUP-[A-Z]{2}-[A-Z0-9-]+$') OR
        (entity_type = 'product'  AND id ~ '^PRD-[A-Z]+-[A-Z0-9-]+$')
    )
);

CREATE INDEX IF NOT EXISTS entities_type_idx ON entities (entity_type);
CREATE INDEX IF NOT EXISTS entities_search_idx ON entities USING gin (search_vector);
CREATE INDEX IF NOT EXISTS entities_name_trgm_idx ON entities USING gin (name gin_trgm_ops);

-- ---------------------------------------------------------------------------
-- Aliases (spellings, abbreviations, Bangla names, brand names)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS entity_aliases (
    id             bigserial PRIMARY KEY,
    entity_id      text NOT NULL REFERENCES entities (id) ON DELETE CASCADE,
    alias          text NOT NULL,
    alias_language text,                    -- e.g., en, bn
    source         text,
    captured_at    timestamptz NOT NULL DEFAULT now(),
    UNIQUE (entity_id, alias)
);

CREATE INDEX IF NOT EXISTS entity_aliases_alias_trgm_idx ON entity_aliases USING gin (alias gin_trgm_ops);
CREATE INDEX IF NOT EXISTS entity_aliases_entity_idx ON entity_aliases (entity_id);

-- ---------------------------------------------------------------------------
-- Knowledge graph edges (buyers <-> ministries <-> tenders <-> suppliers <-> products)
-- Endpoints may be entity, opportunity, or project IDs, so they are stored as text.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS entity_edges (
    id               bigserial PRIMARY KEY,
    from_id          text NOT NULL,
    relation         text NOT NULL,         -- e.g., parent_of, supplies, manufactures, procured, bid_on, won, local_agent_for
    to_id            text NOT NULL,
    attributes       jsonb NOT NULL DEFAULT '{}'::jsonb,
    source           text,
    provenance_tier  text CHECK (provenance_tier IN ('verified', 'reported', 'inferred')),
    effective_from   date,
    effective_to     date,
    captured_at      timestamptz NOT NULL DEFAULT now(),
    UNIQUE (from_id, relation, to_id, effective_from)
);

CREATE INDEX IF NOT EXISTS entity_edges_from_idx ON entity_edges (from_id, relation);
CREATE INDEX IF NOT EXISTS entity_edges_to_idx ON entity_edges (to_id, relation);

-- ---------------------------------------------------------------------------
-- Opportunities (OPP-*)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS opportunities (
    id                 text PRIMARY KEY CHECK (id ~ '^OPP-[0-9]{4}-[0-9]{3,}$'),
    title              text NOT NULL,
    status             text NOT NULL DEFAULT 'intake'
                       CHECK (status IN ('intake', 'qualifying', 'pursuing', 'submitted', 'won', 'lost', 'no_bid', 'cancelled')),
    buyer_id           text REFERENCES entities (id),
    country            text,
    product_ids        text[] NOT NULL DEFAULT '{}',
    supplier_candidates text[] NOT NULL DEFAULT '{}',
    tender_reference   text,
    deadline           date,
    estimated_value    numeric,
    currency           text,
    focus_status       text CHECK (focus_status IN ('in_focus', 'out_of_focus')),
    fit_score          numeric CHECK (fit_score BETWEEN 0 AND 100),
    rubric_version     text,
    score_breakdown    jsonb,
    confidence         text CHECK (confidence IN ('high', 'medium', 'low')),
    source_refs        jsonb NOT NULL DEFAULT '[]'::jsonb,
    owner              text,
    linear_ref         text,
    record_path        text,                -- registers/opportunities/<id>.md
    created_at         timestamptz NOT NULL DEFAULT now(),
    updated_at         timestamptz NOT NULL DEFAULT now(),
    search_vector      tsvector GENERATED ALWAYS AS (to_tsvector('simple', coalesce(title, '') || ' ' || coalesce(tender_reference, ''))) STORED,
    embedding          vector
);

CREATE INDEX IF NOT EXISTS opportunities_buyer_idx ON opportunities (buyer_id);
CREATE INDEX IF NOT EXISTS opportunities_status_idx ON opportunities (status);
CREATE INDEX IF NOT EXISTS opportunities_search_idx ON opportunities USING gin (search_vector);

-- ---------------------------------------------------------------------------
-- Projects (PRJ-*), created from won opportunities
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS projects (
    id               text PRIMARY KEY CHECK (id ~ '^PRJ-[0-9]{4}-[0-9]{3,}$'),
    title            text NOT NULL,
    opportunity_id   text REFERENCES opportunities (id),
    buyer_id         text REFERENCES entities (id),
    product_ids      text[] NOT NULL DEFAULT '{}',
    supplier_ids     text[] NOT NULL DEFAULT '{}',
    contract_ref     text,
    email_tag        text,
    linear_project   text,
    owner            text,
    status           text NOT NULL DEFAULT 'mobilizing'
                     CHECK (status IN ('mobilizing', 'in_delivery', 'on_hold', 'completed', 'closed', 'cancelled')),
    start_date       date,
    end_date         date,
    workspace_path   text,                  -- registers/projects/<id>/
    created_at       timestamptz NOT NULL DEFAULT now(),
    updated_at       timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS projects_buyer_idx ON projects (buyer_id);
CREATE INDEX IF NOT EXISTS projects_status_idx ON projects (status);

-- ---------------------------------------------------------------------------
-- Intelligence notes (normalized emails, articles, tenders)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS intelligence_notes (
    id                     text PRIMARY KEY,
    title                  text NOT NULL,
    format                 text CHECK (format IN ('email', 'tender_notice', 'tender_document', 'article', 'brochure', 'meeting_note', 'other')),
    domain                 text,
    industry               text,
    sector                 text,
    geography              text,
    entity_ids             text[] NOT NULL DEFAULT '{}',
    opportunity_ids        text[] NOT NULL DEFAULT '{}',
    project_ids            text[] NOT NULL DEFAULT '{}',
    summary                text,
    body_markdown          text,
    source_type            text CHECK (source_type IN ('url', 'email', 'document')),
    source_ref             text,
    raw_location           text,
    published_at           timestamptz,
    effective_date         date,
    captured_at            timestamptz NOT NULL DEFAULT now(),
    provenance_tier        text NOT NULL CHECK (provenance_tier IN ('verified', 'reported', 'inferred')),
    captured_by            text,
    subscription_id        text,
    classification_status  text NOT NULL DEFAULT 'classified' CHECK (classification_status IN ('classified', 'unclassified')),
    search_vector          tsvector GENERATED ALWAYS AS (
                               to_tsvector('simple', coalesce(title, '') || ' ' || coalesce(summary, '') || ' ' || coalesce(body_markdown, ''))
                           ) STORED,
    embedding              vector
);

CREATE INDEX IF NOT EXISTS intelligence_notes_entities_idx ON intelligence_notes USING gin (entity_ids);
CREATE INDEX IF NOT EXISTS intelligence_notes_search_idx ON intelligence_notes USING gin (search_vector);
CREATE INDEX IF NOT EXISTS intelligence_notes_captured_idx ON intelligence_notes (captured_at);

-- ---------------------------------------------------------------------------
-- Decisions & assumptions (bid/no-bid, supplier selection, policy changes)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS decisions (
    id               text PRIMARY KEY CHECK (id ~ '^DEC-[0-9]{4}-[0-9]{3,}$'),
    decided_on       date NOT NULL,
    decided_by       text,
    recommended_by   text,
    decision_type    text NOT NULL CHECK (decision_type IN ('bid', 'no_bid', 'pursue', 'drop', 'supplier_select', 'policy_change', 'other')),
    related_ids      text[] NOT NULL DEFAULT '{}',
    decision         text NOT NULL,
    options          text,
    rationale        text,
    assumptions      jsonb NOT NULL DEFAULT '[]'::jsonb,
    evidence         jsonb NOT NULL DEFAULT '[]'::jsonb,
    outcome          text NOT NULL DEFAULT 'pending' CHECK (outcome IN ('pending', 'won', 'lost', 'not_applicable')),
    outcome_recorded_at timestamptz,
    supersedes_id    text REFERENCES decisions (id),
    record_path      text,                  -- registers/decisions/<id>.md
    captured_at      timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS decisions_related_idx ON decisions USING gin (related_ids);

-- ---------------------------------------------------------------------------
-- Telemetry runs (see telemetry/schema.json)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS telemetry_runs (
    run_id                      text PRIMARY KEY,
    worker                      text NOT NULL,   -- e.g., grok, gemini, claude, github_actions, cloudflare_worker, power_automate
    workflow                    text,            -- e.g., intake, knowledge, scoring, delivery, overnight_batch
    trigger                     text CHECK (trigger IN ('manual', 'schedule', 'event', 'webhook')),
    started_at                  timestamptz NOT NULL,
    finished_at                 timestamptz,
    status                      text NOT NULL CHECK (status IN ('running', 'success', 'partial', 'failed', 'stalled')),
    items_processed             integer NOT NULL DEFAULT 0,
    items_failed                integer NOT NULL DEFAULT 0,
    citation_accuracy           numeric CHECK (citation_accuracy BETWEEN 0 AND 1),
    task_success                boolean,
    batch_error_rate            numeric CHECK (batch_error_rate BETWEEN 0 AND 1),
    quota_or_rate_limit_hits    integer NOT NULL DEFAULT 0,
    drafts_reviewed             integer NOT NULL DEFAULT 0,
    drafts_accepted_min_edits   integer NOT NULL DEFAULT 0,
    human_escalations           integer NOT NULL DEFAULT 0,
    qualified_tenders_early     integer NOT NULL DEFAULT 0,
    hours_saved_estimate        numeric,
    related_ids                 text[] NOT NULL DEFAULT '{}',
    error_summary               text,
    replay_ref                  text,            -- pointer to reproducible failure replay in evals/
    details                     jsonb NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS telemetry_runs_started_idx ON telemetry_runs (started_at);
CREATE INDEX IF NOT EXISTS telemetry_runs_status_idx ON telemetry_runs (status);

COMMIT;

-- Vector index guidance (do NOT create at scaffold time):
--   Up to ~20k rows: no vector index; use exact search, e.g.
--     SELECT id, embedding <=> $1 AS distance FROM intelligence_notes
--     WHERE embedding IS NOT NULL ORDER BY distance LIMIT 10;
--   Past ~50k rows: fix the dimension (ALTER COLUMN embedding TYPE vector(N)) and add
--     CREATE INDEX ... USING hnsw (embedding vector_cosine_ops);
--   Skip IVF-PQ and DiskANN.
