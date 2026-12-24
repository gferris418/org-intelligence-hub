-- org-intelligence-hub: Neon (Serverless Postgres + pgvector) schema
-- Schema version: 15 (single-owner consolidated RLS; scoped service logins; status compatibility)
-- Apply to a fresh Neon database (see db/README.md):
--   psql "$DB_PRIMARY_URL" -f db/neon-schema.sql
-- The connection string is a secret: keep it in GitHub Secrets / local .env only.
--
-- This file defines the schema for a NEW database. If an earlier version was
-- already applied, write a migration instead of re-running this file.
--
-- Conventions
--   * Canonical IDs are text primary keys:
--       OWN-*  our operating companies      ENT-BUY-*  buyers
--       ENT-SUP-*  suppliers                PRD-*  products
--       OPP-*  opportunities                PRJ-*  projects        DEC-*  decisions
--       PER-*  people (canonical identity)  ROLE-*  party-role assignments
--       TEV-*  temporal events              OBS-*   indicator observations   FCST-*  forecasts
--       AWD-*  opportunity awards
--   * Dimensions on records: own_company_id(s), country_code, sector, domain, industry.
--   * Business Ontology metadata: version, steward, source_of_record, verified_at.
--   * Decision Ontology: a decision is ABOUT an object (target_type, target_id),
--     BINDS an owner (owner, authority_limit), and SUPERSEDES an older one
--     (state, supersedes_decision_id); evidence, review_date, expires_at.
--     "Which decision superseded X" is derived: SELECT id FROM decisions WHERE supersedes_decision_id = X.
--   * Business Ontology objects: our companies, buyers, suppliers, products,
--     opportunities, projects (opportunities and projects are Markdown records
--     in registers/ mirrored here).
--   * provenance_tier: verified | reported | inferred
--   * Bi-temporal facts: effective_date (when true) vs captured_at (when learned).
--   * Embeddings: pgvector column without fixed dimension until the embedding
--     model is chosen. Flat exact search up to ~20k rows; add an HNSW index
--     only past ~50k rows (requires a fixed dimension, e.g. vector(N)).

BEGIN;

CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- ---------------------------------------------------------------------------
-- Own operating companies (OWN-*)  -- Business Ontology
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS own_companies (
    id                      text PRIMARY KEY CHECK (id ~ '^OWN-[A-Z]{2}-[A-Z0-9-]+$'),
    name                    text NOT NULL,
    country_code            text CHECK (country_code ~ '^[A-Z]{2}$'),
    countries_of_operation  text[] NOT NULL DEFAULT '{}',
    type                    text CHECK (type IS NULL OR type IN ('holding', 'operating', 'subsidiary', 'joint_venture', 'branch', 'other')),  -- registry/companies.yaml: type
    aliases                 text[] NOT NULL DEFAULT '{}',   -- trade names, abbreviations, local-language names
    parent_own_company_id   text REFERENCES own_companies (id),
    org_type                text CHECK (org_type IS NULL OR org_type IN ('corporation', 'government_ministry', 'armed_forces', 'hybrid_soe', 'international_org', 'ngo', 'partnership', 'cooperative', 'educational_institution', 'voluntary_association', 'committee')),
    parent_org_id           text,           -- OWN-* or ENT-* parent organization; may cross own_companies/entities, so no FK (CI checks references and cycles)
    unit_type               text CHECK (unit_type IS NULL OR unit_type IN ('legal_entity', 'ministry', 'directorate', 'department', 'committee', 'branch', 'subsidiary')),
    sectors                 text[] NOT NULL DEFAULT '{}',
    domains                 text[] NOT NULL DEFAULT '{}',
    industries              text[] NOT NULL DEFAULT '{}',
    status                  text NOT NULL DEFAULT 'unknown' CHECK (status IN ('active', 'inactive', 'planned', 'unknown')),
    attributes              jsonb NOT NULL DEFAULT '{}'::jsonb,
    version                 integer NOT NULL DEFAULT 1,
    steward                 text,
    source_of_record        text,
    verified_at             date,
    captured_at             timestamptz NOT NULL DEFAULT now(),
    updated_at              timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT own_companies_parent_org_format CHECK (parent_org_id IS NULL OR parent_org_id ~ '^(OWN|ENT-BUY|ENT-SUP)-[A-Z]{2}-[A-Z0-9-]+$'),
    CONSTRAINT own_companies_parent_org_not_self CHECK (parent_org_id IS NULL OR parent_org_id <> id)
);

-- ---------------------------------------------------------------------------
-- Canonical entities (buyers, suppliers, products)  -- Business Ontology
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS entities (
    id                text PRIMARY KEY,
    entity_type       text NOT NULL CHECK (entity_type IN ('buyer', 'supplier', 'product')),
    name              text NOT NULL,
    country_code      text CHECK (country_code ~ '^[A-Z]{2}$'),
    sector            text,
    domain            text,
    industry          text,
    own_company_ids   text[] NOT NULL DEFAULT '{}',   -- OWN-* IDs (validated by application/CI; arrays cannot use FK)
    type              text,                 -- registry YAML field `type`: e.g., organization type, manufacturer, category
    parent_id         text REFERENCES entities (id),
    org_type          text CHECK (org_type IS NULL OR org_type IN ('corporation', 'government_ministry', 'armed_forces', 'hybrid_soe', 'international_org', 'ngo', 'partnership', 'cooperative', 'educational_institution', 'voluntary_association', 'committee')),
    parent_org_id     text,                 -- OWN-* or ENT-* parent organization (buyers/suppliers); CI checks references and cycles
    unit_type         text CHECK (unit_type IS NULL OR unit_type IN ('legal_entity', 'ministry', 'directorate', 'department', 'committee', 'branch', 'subsidiary')),
    focus_domains     text[] NOT NULL DEFAULT '{}',   -- focus list IDs from domain packs
    status            text NOT NULL DEFAULT 'seeded'
                      CHECK (status IN ('seeded', 'candidate', 'verified', 'inactive', 'superseded')),
    superseded_by     text REFERENCES entities (id),
    attributes        jsonb NOT NULL DEFAULT '{}'::jsonb,
    source            text,
    provenance_tier   text CHECK (provenance_tier IN ('verified', 'reported', 'inferred')),
    version           integer NOT NULL DEFAULT 1,
    steward           text,
    source_of_record  text,
    verified_at       date,
    effective_date    date,
    captured_at       timestamptz NOT NULL DEFAULT now(),
    updated_at        timestamptz NOT NULL DEFAULT now(),
    search_vector     tsvector GENERATED ALWAYS AS (to_tsvector('simple', coalesce(name, ''))) STORED,
    embedding         vector,
    embedding_model   text,                 -- v12: model that produced embedding
    embedding_dim     integer,              -- v12: dimension of embedding
    CONSTRAINT entities_id_format CHECK (
        (entity_type = 'buyer'    AND id ~ '^ENT-BUY-[A-Z]{2}-[A-Z0-9-]+$') OR
        (entity_type = 'supplier' AND id ~ '^ENT-SUP-[A-Z]{2}-[A-Z0-9-]+$') OR
        (entity_type = 'product'  AND id ~ '^PRD-[A-Z]+-[A-Z0-9-]+$')
    )
);

CREATE INDEX IF NOT EXISTS entities_type_idx ON entities (entity_type);
CREATE INDEX IF NOT EXISTS entities_dims_idx ON entities (country_code, domain, sector);
CREATE INDEX IF NOT EXISTS entities_own_companies_idx ON entities USING gin (own_company_ids);
CREATE INDEX IF NOT EXISTS entities_search_idx ON entities USING gin (search_vector);
CREATE INDEX IF NOT EXISTS entities_name_trgm_idx ON entities USING gin (name gin_trgm_ops);

-- ---------------------------------------------------------------------------
-- Aliases (spellings, abbreviations, local-language names, brand names)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS entity_aliases (
    id             bigserial PRIMARY KEY,
    entity_id      text NOT NULL REFERENCES entities (id) ON DELETE CASCADE,
    alias          text NOT NULL,
    alias_language text,                    -- ISO 639-1 language code, e.g., en
    source         text,
    captured_at    timestamptz NOT NULL DEFAULT now(),
    UNIQUE (entity_id, alias)
);

CREATE INDEX IF NOT EXISTS entity_aliases_alias_trgm_idx ON entity_aliases USING gin (alias gin_trgm_ops);
CREATE INDEX IF NOT EXISTS entity_aliases_entity_idx ON entity_aliases (entity_id);

-- ---------------------------------------------------------------------------
-- Knowledge graph edges (own companies <-> buyers <-> organizations <-> past opportunities <-> suppliers <-> products)
-- Endpoints may be own company, entity, opportunity, project, or decision IDs, so they are stored as text.
-- Multi-hop traversal uses recursive CTEs; no separate graph database is needed.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS entity_edges (
    id               bigserial PRIMARY KEY,
    from_id          text NOT NULL,
    relation         text NOT NULL,         -- e.g., parent_of, supplies, manufactures, procured, bid_on, won, local_agent_for, pursues
    to_id            text NOT NULL,
    own_company_id   text REFERENCES own_companies (id),
    country_code     text CHECK (country_code ~ '^[A-Z]{2}$'),
    sector           text,
    domain           text,
    industry         text,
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
                       CHECK (status IN ('signal', 'hypothesis', 'pre_solicitation', 'intake', 'qualifying', 'pursuing', 'submitted', 'won', 'lost', 'no_bid', 'cancelled')),
    own_company_id     text REFERENCES own_companies (id),
    buyer_id           text REFERENCES entities (id),
    country_code       text CHECK (country_code ~ '^[A-Z]{2}$'),
    sector             text,
    domain             text,
    industry           text,
    product_ids        text[] NOT NULL DEFAULT '{}',
    supplier_candidates text[] NOT NULL DEFAULT '{}',
    tender_reference   text,
    deadline           date,
    estimated_value    numeric,
    currency           text CONSTRAINT opportunities_currency_iso4217 CHECK (currency IS NULL OR currency ~ '^[A-Z]{3}$'),   -- ISO 4217, e.g. USD, BDT, EUR
    focus_pack         text,
    focus_status       text CHECK (focus_status IN ('in_focus', 'out_of_focus', 'no_focus_list')),
    fit_score          numeric CHECK (fit_score BETWEEN 0 AND 100),
    rubric_version     text,
    score_breakdown    jsonb,
    confidence         text CHECK (confidence IN ('high', 'medium', 'low')),
    source_refs        jsonb NOT NULL DEFAULT '[]'::jsonb,
    owner              text,
    linear_ref         text,
    record_path        text,                -- registers/opportunities/<id>.md
    retention_class    text CHECK (retention_class IS NULL OR retention_class IN ('permanent', 'project_plus_5y', 'tender_plus_2y', 'ephemeral_90d')),
    confidentiality_tier text NOT NULL DEFAULT 'Internal' CHECK (confidentiality_tier IN ('Public', 'Internal', 'Confidential-NDA', 'Restricted')),
    version            integer NOT NULL DEFAULT 1,
    steward            text,
    source_of_record   text,
    verified_at        date,
    created_at         timestamptz NOT NULL DEFAULT now(),
    updated_at         timestamptz NOT NULL DEFAULT now(),
    search_vector      tsvector GENERATED ALWAYS AS (to_tsvector('simple', coalesce(title, '') || ' ' || coalesce(tender_reference, ''))) STORED,
    embedding          vector,
    embedding_model    text,                -- v12: model that produced embedding
    embedding_dim      integer              -- v12: dimension of embedding
);

CREATE INDEX IF NOT EXISTS opportunities_buyer_idx ON opportunities (buyer_id);
CREATE INDEX IF NOT EXISTS opportunities_status_idx ON opportunities (status);
CREATE INDEX IF NOT EXISTS opportunities_dims_idx ON opportunities (own_company_id, country_code, domain);
CREATE INDEX IF NOT EXISTS opportunities_search_idx ON opportunities USING gin (search_vector);

-- ---------------------------------------------------------------------------
-- Projects (PRJ-*), created from won opportunities
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS projects (
    id               text PRIMARY KEY CHECK (id ~ '^PRJ-[0-9]{4}-[0-9]{3,}$'),
    title            text NOT NULL,
    opportunity_id   text REFERENCES opportunities (id),
    own_company_id   text REFERENCES own_companies (id),
    buyer_id         text REFERENCES entities (id),
    country_code     text CHECK (country_code ~ '^[A-Z]{2}$'),
    sector           text,
    domain           text,
    industry         text,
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
    retention_class  text CHECK (retention_class IS NULL OR retention_class IN ('permanent', 'project_plus_5y', 'tender_plus_2y', 'ephemeral_90d')),
    confidentiality_tier text NOT NULL DEFAULT 'Internal' CHECK (confidentiality_tier IN ('Public', 'Internal', 'Confidential-NDA', 'Restricted')),
    version          integer NOT NULL DEFAULT 1,
    steward          text,
    source_of_record text,
    verified_at      date,
    created_at       timestamptz NOT NULL DEFAULT now(),
    updated_at       timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS projects_buyer_idx ON projects (buyer_id);
CREATE INDEX IF NOT EXISTS projects_status_idx ON projects (status);
CREATE INDEX IF NOT EXISTS projects_dims_idx ON projects (own_company_id, country_code, domain);

-- ---------------------------------------------------------------------------
-- Intelligence notes (normalized emails, articles, tenders)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS intelligence_notes (
    id                     text PRIMARY KEY,
    title                  text NOT NULL,
    own_company_ids        text[] NOT NULL DEFAULT '{}',
    country_code           text CHECK (country_code ~ '^[A-Z]{2}$'),
    format                 text CHECK (format IN ('email', 'tender_notice', 'tender_document', 'article', 'brochure', 'meeting_note', 'contract', 'other')),
    domain                 text,
    industry               text,
    sector                 text,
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
    retention_class        text CHECK (retention_class IS NULL OR retention_class IN ('permanent', 'project_plus_5y', 'tender_plus_2y', 'ephemeral_90d')),
    confidentiality_tier   text NOT NULL DEFAULT 'Internal' CHECK (confidentiality_tier IN ('Public', 'Internal', 'Confidential-NDA', 'Restricted')),
    -- v7 metadata: descriptive / structural / administrative
    language               text CHECK (language IS NULL OR language ~ '^[a-z]{2}$'),   -- ISO 639-1, e.g. en, bn
    mime_type              text,
    page_count             integer CHECK (page_count IS NULL OR page_count >= 0),
    content_hash           text CHECK (content_hash IS NULL OR content_hash ~ '^[a-f0-9]{64}$'),   -- SHA-256 of normalized content, lowercase hex
    rights_status          text DEFAULT 'unknown' CHECK (rights_status IN ('public', 'licensed', 'confidential', 'unknown')),
    attachments            jsonb DEFAULT '[]'::jsonb,   -- [{name, mime_type, storage_uri, content_hash}]
    -- v7 provenance
    publisher              text,
    author                 text,
    dateline               text,
    article_type           text CHECK (article_type IS NULL OR article_type IN ('breaking_news', 'report', 'tender_notice', 'official_release', 'analysis', 'opinion', 'correspondence', 'other')),
    source_role            text CHECK (source_role IS NULL OR source_role IN ('primary', 'secondary')),
    canonical_url          text,
    -- v7 deduplication and correction lineage
    duplicate_of           text,            -- NOTE id of the canonical copy (near-duplicates); not itself
    supersedes_note_id     text,            -- NOTE id this update/correction/retraction replaces; not itself
    correction_note        text,
    CONSTRAINT intelligence_notes_duplicate_of_not_self CHECK (duplicate_of IS NULL OR duplicate_of <> id),
    CONSTRAINT intelligence_notes_supersedes_not_self CHECK (supersedes_note_id IS NULL OR supersedes_note_id <> id),
    search_vector          tsvector GENERATED ALWAYS AS (
                               to_tsvector('simple', coalesce(title, '') || ' ' || coalesce(summary, '') || ' ' || coalesce(body_markdown, ''))
                           ) STORED,
    embedding              vector,
    embedding_model        text,            -- v12: model that produced embedding
    embedding_dim          integer          -- v12: dimension of embedding
);

CREATE INDEX IF NOT EXISTS intelligence_notes_entities_idx ON intelligence_notes USING gin (entity_ids);
CREATE INDEX IF NOT EXISTS intelligence_notes_own_companies_idx ON intelligence_notes USING gin (own_company_ids);
CREATE INDEX IF NOT EXISTS intelligence_notes_dims_idx ON intelligence_notes (country_code, domain, sector);
CREATE INDEX IF NOT EXISTS intelligence_notes_search_idx ON intelligence_notes USING gin (search_vector);
CREATE INDEX IF NOT EXISTS intelligence_notes_captured_idx ON intelligence_notes (captured_at);

-- ---------------------------------------------------------------------------
-- Decisions  -- Decision Ontology
-- A decision is ABOUT an object, BINDS an owner, and SUPERSEDES an older one.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS decisions (
    id                        text PRIMARY KEY CHECK (id ~ '^DEC-[0-9]{4}-[0-9]{3,}$'),
    decision_type             text NOT NULL CHECK (decision_type IN ('bid', 'no_bid', 'pursue', 'drop', 'supplier_select', 'commitment', 'approval', 'exception', 'policy_change', 'other', 'standard', 'policy')),
    target_type               text NOT NULL CHECK (target_type IN ('own_company', 'buyer', 'supplier', 'product', 'opportunity', 'project', 'policy', 'subscription', 'other')),
    target_id                 text NOT NULL,
    own_company_id            text REFERENCES own_companies (id),
    country_code              text CHECK (country_code ~ '^[A-Z]{2}$'),
    sector                    text,
    domain                    text,
    industry                  text,
    owner                     text,
    authority_limit           text,
    recommended_by            text,
    state                     text NOT NULL DEFAULT 'proposed' CHECK (state IN ('proposed', 'active', 'superseded')),
    supersedes_decision_id    text REFERENCES decisions (id),
    decision                  text NOT NULL,
    options                   text,
    rationale                 text,
    assumptions               jsonb NOT NULL DEFAULT '[]'::jsonb,
    evidence                  jsonb NOT NULL DEFAULT '[]'::jsonb,
    decided_on                date,
    review_date               date,
    expires_at                date,
    outcome                   text NOT NULL DEFAULT 'pending' CHECK (outcome IN ('pending', 'won', 'lost', 'not_applicable')),
    outcome_recorded_at       timestamptz,
    related_ids               text[] NOT NULL DEFAULT '{}',
    record_path               text,                  -- registers/decisions/<id>.md
    retention_class           text CHECK (retention_class IS NULL OR retention_class IN ('permanent', 'project_plus_5y', 'tender_plus_2y', 'ephemeral_90d')),
    confidentiality_tier      text NOT NULL DEFAULT 'Internal' CHECK (confidentiality_tier IN ('Public', 'Internal', 'Confidential-NDA', 'Restricted')),
    captured_at               timestamptz NOT NULL DEFAULT now(),
    updated_at                timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT decisions_no_self_supersede CHECK (supersedes_decision_id IS NULL OR supersedes_decision_id <> id)
);

CREATE INDEX IF NOT EXISTS decisions_target_idx ON decisions (target_type, target_id);
CREATE INDEX IF NOT EXISTS decisions_state_idx ON decisions (state);
CREATE INDEX IF NOT EXISTS decisions_dims_idx ON decisions (own_company_id, country_code, domain);
CREATE INDEX IF NOT EXISTS decisions_supersedes_idx ON decisions (supersedes_decision_id);
CREATE INDEX IF NOT EXISTS decisions_related_idx ON decisions USING gin (related_ids);

-- ---------------------------------------------------------------------------
-- Telemetry runs (see telemetry/schema.json)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS telemetry_runs (
    run_id                      text PRIMARY KEY,
    worker                      text NOT NULL,   -- e.g., assistant name, github_actions, cloudflare_worker, power_automate
    workflow                    text,            -- e.g., intake, knowledge, scoring, delivery, overnight_batch
    trigger                     text CHECK (trigger IN ('manual', 'schedule', 'event', 'webhook')),
    own_company_id              text REFERENCES own_companies (id),
    country_code                text CHECK (country_code ~ '^[A-Z]{2}$'),
    sector                      text,
    domain                      text,
    industry                    text,
    model_class                 text CHECK (model_class IN ('fast', 'strong', 'mixed')),  -- see policies/agent-operations.md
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
    qualified_opportunities_early integer NOT NULL DEFAULT 0,
    hours_saved_estimate        numeric,
    guardrail_failures          integer NOT NULL DEFAULT 0,
    related_ids                 text[] NOT NULL DEFAULT '{}',
    error_summary               text,
    replay_ref                  text,            -- pointer to reproducible failure replay in evals/
    details                     jsonb NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS telemetry_runs_started_idx ON telemetry_runs (started_at);
CREATE INDEX IF NOT EXISTS telemetry_runs_status_idx ON telemetry_runs (status);
CREATE INDEX IF NOT EXISTS telemetry_runs_dims_idx ON telemetry_runs (own_company_id, country_code, domain);


-- ---------------------------------------------------------------------------
-- People (PER-*)  -- Party-Role pattern: immutable canonical person identity
-- Roles are NOT stored here; see party_roles. Personal data only as needed;
-- never store credentials or identity document numbers.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS people (
    id                   text PRIMARY KEY CHECK (id ~ '^PER-[A-Z]{2}-[A-Z0-9-]+$'),
    display_name         text NOT NULL,
    aliases              text[] NOT NULL DEFAULT '{}',
    country_code         text CHECK (country_code ~ '^[A-Z]{2}$'),
    status               text NOT NULL DEFAULT 'unverified' CHECK (status IN ('active', 'inactive', 'unverified')),
    confidentiality_tier text NOT NULL DEFAULT 'Internal' CHECK (confidentiality_tier IN ('Public', 'Internal', 'Confidential-NDA', 'Restricted')),
    retention_class      text CHECK (retention_class IS NULL OR retention_class IN ('permanent', 'project_plus_5y', 'tender_plus_2y', 'ephemeral_90d')),
    notes                text,
    attributes           jsonb NOT NULL DEFAULT '{}'::jsonb,
    version              integer NOT NULL DEFAULT 1,
    steward              text,
    source_of_record     text,
    verified_at          date,
    captured_at          timestamptz NOT NULL DEFAULT now(),
    updated_at           timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS people_name_trgm_idx ON people USING gin (display_name gin_trgm_ops);

-- ---------------------------------------------------------------------------
-- Party roles (ROLE-*)  -- Party-Role pattern: time-bounded, many-to-many roles
-- party (person or organization) --role_type--> target organization.
-- party_id / target_org_id may point to people, own_companies, or entities,
-- so they are stored as text; referential integrity is checked by CI for YAML.
-- Role changes close the old row (valid_to, status 'ended') and add a new row.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS party_roles (
    id                   text PRIMARY KEY CHECK (id ~ '^ROLE-[0-9]{4}-[0-9]{3,}$'),
    party_type           text NOT NULL CHECK (party_type IN ('person', 'organization')),
    party_id             text NOT NULL,
    target_org_id        text NOT NULL,
    role_type            text NOT NULL,
    influence_type       text CHECK (influence_type IS NULL OR influence_type IN ('formal_approver', 'committee_voter', 'technical_recommender', 'informal_influencer', 'gatekeeper')),
    own_company_id       text REFERENCES own_companies (id),
    valid_from           date NOT NULL,
    valid_to             date,
    is_current           boolean NOT NULL DEFAULT true,
    status               text NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'ended', 'suspended', 'planned')),
    authority_limit      text,
    ownership_pct        numeric CHECK (ownership_pct IS NULL OR ownership_pct BETWEEN 0 AND 100),
    confidentiality_tier text NOT NULL DEFAULT 'Internal' CHECK (confidentiality_tier IN ('Public', 'Internal', 'Confidential-NDA', 'Restricted')),
    retention_class      text CHECK (retention_class IS NULL OR retention_class IN ('permanent', 'project_plus_5y', 'tender_plus_2y', 'ephemeral_90d')),
    notes                text,
    version              integer NOT NULL DEFAULT 1,
    steward              text,
    source_of_record     text,
    verified_at          date,
    captured_at          timestamptz NOT NULL DEFAULT now(),
    updated_at           timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT party_roles_party_id_matches_type CHECK (
        (party_type = 'person'       AND party_id ~ '^PER-[A-Z]{2}-[A-Z0-9-]+$') OR
        (party_type = 'organization' AND party_id ~ '^(OWN|ENT-BUY|ENT-SUP)-[A-Z]{2}-[A-Z0-9-]+$')
    ),
    CONSTRAINT party_roles_target_org_format CHECK (target_org_id ~ '^(OWN|ENT-BUY|ENT-SUP)-[A-Z]{2}-[A-Z0-9-]+$'),
    CONSTRAINT party_roles_valid_range CHECK (valid_to IS NULL OR valid_to >= valid_from),
    CONSTRAINT party_roles_ended_not_current CHECK (status <> 'ended' OR is_current = false)
);

CREATE INDEX IF NOT EXISTS party_roles_party_idx ON party_roles (party_id);
CREATE INDEX IF NOT EXISTS party_roles_target_idx ON party_roles (target_org_id);
CREATE INDEX IF NOT EXISTS party_roles_role_type_idx ON party_roles (role_type);
CREATE INDEX IF NOT EXISTS party_roles_active_idx ON party_roles (party_id, target_org_id) WHERE valid_to IS NULL;
CREATE INDEX IF NOT EXISTS party_roles_own_company_idx ON party_roles (own_company_id);


-- ---------------------------------------------------------------------------
-- Additive upgrades for databases created by an earlier version of this file.
-- Safe to re-run: ADD COLUMN IF NOT EXISTS. Fresh databases already have these columns.
-- ---------------------------------------------------------------------------
ALTER TABLE opportunities      ADD COLUMN IF NOT EXISTS retention_class text CHECK (retention_class IS NULL OR retention_class IN ('permanent', 'project_plus_5y', 'tender_plus_2y', 'ephemeral_90d'));
ALTER TABLE opportunities      ADD COLUMN IF NOT EXISTS confidentiality_tier text NOT NULL DEFAULT 'Internal' CHECK (confidentiality_tier IN ('Public', 'Internal', 'Confidential-NDA', 'Restricted'));
ALTER TABLE projects           ADD COLUMN IF NOT EXISTS retention_class text CHECK (retention_class IS NULL OR retention_class IN ('permanent', 'project_plus_5y', 'tender_plus_2y', 'ephemeral_90d'));
ALTER TABLE projects           ADD COLUMN IF NOT EXISTS confidentiality_tier text NOT NULL DEFAULT 'Internal' CHECK (confidentiality_tier IN ('Public', 'Internal', 'Confidential-NDA', 'Restricted'));
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS retention_class text CHECK (retention_class IS NULL OR retention_class IN ('permanent', 'project_plus_5y', 'tender_plus_2y', 'ephemeral_90d'));
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS confidentiality_tier text NOT NULL DEFAULT 'Internal' CHECK (confidentiality_tier IN ('Public', 'Internal', 'Confidential-NDA', 'Restricted'));
ALTER TABLE decisions          ADD COLUMN IF NOT EXISTS retention_class text CHECK (retention_class IS NULL OR retention_class IN ('permanent', 'project_plus_5y', 'tender_plus_2y', 'ephemeral_90d'));
ALTER TABLE decisions          ADD COLUMN IF NOT EXISTS confidentiality_tier text NOT NULL DEFAULT 'Internal' CHECK (confidentiality_tier IN ('Public', 'Internal', 'Confidential-NDA', 'Restricted'));


-- ---------------------------------------------------------------------------
-- v6: organization structure (org_type, parent_org_id, unit_type) and influence_type.
-- Safe to re-run. Columns are added if missing; constraints are added only if absent.
-- ---------------------------------------------------------------------------
ALTER TABLE own_companies ADD COLUMN IF NOT EXISTS org_type text;
ALTER TABLE own_companies ADD COLUMN IF NOT EXISTS parent_org_id text;
ALTER TABLE own_companies ADD COLUMN IF NOT EXISTS unit_type text;
ALTER TABLE entities      ADD COLUMN IF NOT EXISTS org_type text;
ALTER TABLE entities      ADD COLUMN IF NOT EXISTS parent_org_id text;
ALTER TABLE entities      ADD COLUMN IF NOT EXISTS unit_type text;
ALTER TABLE party_roles   ADD COLUMN IF NOT EXISTS influence_type text;

DO $$
DECLARE
    c record;
BEGIN
    FOR c IN
        SELECT * FROM (VALUES
            ('own_companies', 'own_companies_org_type_check',  $def$CHECK (org_type IS NULL OR org_type IN ('corporation', 'government_ministry', 'armed_forces', 'hybrid_soe', 'international_org', 'ngo', 'partnership', 'cooperative', 'educational_institution', 'voluntary_association', 'committee'))$def$),
            ('own_companies', 'own_companies_unit_type_check', $def$CHECK (unit_type IS NULL OR unit_type IN ('legal_entity', 'ministry', 'directorate', 'department', 'committee', 'branch', 'subsidiary'))$def$),
            ('own_companies', 'own_companies_parent_org_format', $def$CHECK (parent_org_id IS NULL OR parent_org_id ~ '^(OWN|ENT-BUY|ENT-SUP)-[A-Z]{2}-[A-Z0-9-]+$')$def$),
            ('own_companies', 'own_companies_parent_org_not_self', $def$CHECK (parent_org_id IS NULL OR parent_org_id <> id)$def$),
            ('entities', 'entities_org_type_check',  $def$CHECK (org_type IS NULL OR org_type IN ('corporation', 'government_ministry', 'armed_forces', 'hybrid_soe', 'international_org', 'ngo', 'partnership', 'cooperative', 'educational_institution', 'voluntary_association', 'committee'))$def$),
            ('entities', 'entities_unit_type_check', $def$CHECK (unit_type IS NULL OR unit_type IN ('legal_entity', 'ministry', 'directorate', 'department', 'committee', 'branch', 'subsidiary'))$def$),
            ('entities', 'entities_parent_org_format', $def$CHECK (parent_org_id IS NULL OR parent_org_id ~ '^(OWN|ENT-BUY|ENT-SUP)-[A-Z]{2}-[A-Z0-9-]+$')$def$),
            ('entities', 'entities_parent_org_not_self', $def$CHECK (parent_org_id IS NULL OR parent_org_id <> id)$def$),
            ('party_roles', 'party_roles_influence_type_check', $def$CHECK (influence_type IS NULL OR influence_type IN ('formal_approver', 'committee_voter', 'technical_recommender', 'informal_influencer', 'gatekeeper'))$def$)
        ) AS t(tbl, con, def)
    LOOP
        IF NOT EXISTS (
            SELECT 1 FROM pg_constraint
            WHERE conname = c.con AND conrelid = c.tbl::regclass
        ) THEN
            EXECUTE format('ALTER TABLE %I ADD CONSTRAINT %I %s', c.tbl, c.con, c.def);
        END IF;
    END LOOP;
END
$$;

CREATE INDEX IF NOT EXISTS own_companies_parent_org_idx ON own_companies (parent_org_id);
CREATE INDEX IF NOT EXISTS own_companies_org_type_idx ON own_companies (org_type);
CREATE INDEX IF NOT EXISTS entities_parent_org_idx ON entities (parent_org_id);
CREATE INDEX IF NOT EXISTS entities_org_type_idx ON entities (org_type);
CREATE INDEX IF NOT EXISTS party_roles_influence_type_idx ON party_roles (influence_type);


-- ---------------------------------------------------------------------------
-- v7: intelligence note metadata subtypes, rights, provenance, and deduplication lineage.
-- Safe to re-run. Columns are added if missing; constraints are added only if absent.
-- Lookup indexes are intentionally NOT unique: different own companies may hold
-- separate notes for the same public URL or content (cross-company isolation).
-- ---------------------------------------------------------------------------
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS language text;
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS mime_type text;
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS page_count integer;
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS content_hash text;
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS rights_status text DEFAULT 'unknown';
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS attachments jsonb DEFAULT '[]'::jsonb;
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS publisher text;
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS author text;
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS dateline text;
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS article_type text;
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS source_role text;
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS canonical_url text;
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS duplicate_of text;
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS supersedes_note_id text;
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS correction_note text;

DO $$
DECLARE
    c record;
BEGIN
    FOR c IN
        SELECT * FROM (VALUES
            ('intelligence_notes_language_check', $def$CHECK (language IS NULL OR language ~ '^[a-z]{2}$')$def$),
            ('intelligence_notes_page_count_check', $def$CHECK (page_count IS NULL OR page_count >= 0)$def$),
            ('intelligence_notes_content_hash_check', $def$CHECK (content_hash IS NULL OR content_hash ~ '^[a-f0-9]{64}$')$def$),
            ('intelligence_notes_rights_status_check', $def$CHECK (rights_status IN ('public', 'licensed', 'confidential', 'unknown'))$def$),
            ('intelligence_notes_article_type_check', $def$CHECK (article_type IS NULL OR article_type IN ('breaking_news', 'report', 'tender_notice', 'official_release', 'analysis', 'opinion', 'correspondence', 'other'))$def$),
            ('intelligence_notes_source_role_check', $def$CHECK (source_role IS NULL OR source_role IN ('primary', 'secondary'))$def$),
            ('intelligence_notes_duplicate_of_not_self', $def$CHECK (duplicate_of IS NULL OR duplicate_of <> id)$def$),
            ('intelligence_notes_supersedes_not_self', $def$CHECK (supersedes_note_id IS NULL OR supersedes_note_id <> id)$def$)
        ) AS t(con, def)
    LOOP
        IF NOT EXISTS (
            SELECT 1 FROM pg_constraint
            WHERE conname = c.con AND conrelid = 'intelligence_notes'::regclass
        ) THEN
            EXECUTE format('ALTER TABLE intelligence_notes ADD CONSTRAINT %I %s', c.con, c.def);
        END IF;
    END LOOP;
END
$$;

CREATE INDEX IF NOT EXISTS intelligence_notes_content_hash_idx ON intelligence_notes (content_hash) WHERE content_hash IS NOT NULL;
CREATE INDEX IF NOT EXISTS intelligence_notes_canonical_url_idx ON intelligence_notes (canonical_url) WHERE canonical_url IS NOT NULL;
CREATE INDEX IF NOT EXISTS intelligence_notes_duplicate_of_idx ON intelligence_notes (duplicate_of) WHERE duplicate_of IS NOT NULL;
CREATE INDEX IF NOT EXISTS intelligence_notes_supersedes_idx ON intelligence_notes (supersedes_note_id) WHERE supersedes_note_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS intelligence_notes_rights_status_idx ON intelligence_notes (rights_status);


-- ---------------------------------------------------------------------------
-- v8: ISO 4217 currency codes. Safe to re-run; the constraint is added only if absent.
-- opportunities.currency is the only currency column in this schema.
-- ---------------------------------------------------------------------------
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'opportunities_currency_iso4217' AND conrelid = 'opportunities'::regclass
    ) THEN
        ALTER TABLE opportunities ADD CONSTRAINT opportunities_currency_iso4217
            CHECK (currency IS NULL OR currency ~ '^[A-Z]{3}$');
    END IF;
END
$$;


-- ---------------------------------------------------------------------------
-- v9: multi-scale bitemporal history, indicator observations, forecasts, live-state views.
-- See policies/forecasting-and-calibration.md.
--   * Valid time (valid_from, valid_to) = when a fact held in the real world.
--   * Recorded time (recorded_at)       = when the system learned it.
--   * Append-only: UPDATE and DELETE on temporal_events and indicators are rejected.
--     Corrections and revisions are new rows with supersedes_event_id / supersedes_obs_id.
-- Safe to re-run.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS temporal_events (
    event_id             text PRIMARY KEY CHECK (event_id ~ '^TEV-[0-9]{4}-[0-9]{4,}$'),
    scale_level          text NOT NULL CHECK (scale_level IN ('macro', 'meso', 'micro')),
    event_type           text NOT NULL,
    subject_type         text,
    subject_id           text,
    related_ids          text[] NOT NULL DEFAULT '{}',
    title                text,
    summary              text,
    valid_from           timestamptz NOT NULL,
    valid_to             timestamptz,
    recorded_at          timestamptz NOT NULL DEFAULT now(),
    supersedes_event_id  text REFERENCES temporal_events (event_id),
    is_retraction        boolean NOT NULL DEFAULT false,
    provenance_tier      text NOT NULL DEFAULT 'reported' CHECK (provenance_tier IN ('verified', 'reported', 'inferred')),
    own_company_id       text REFERENCES own_companies (id),
    country_code         text CHECK (country_code IS NULL OR country_code ~ '^[A-Z]{2}$'),
    sector               text,
    domain               text,
    industry             text,
    confidentiality_tier text NOT NULL DEFAULT 'Internal' CHECK (confidentiality_tier IN ('Public', 'Internal', 'Confidential-NDA', 'Restricted')),
    retention_class      text CHECK (retention_class IS NULL OR retention_class IN ('permanent', 'project_plus_5y', 'tender_plus_2y', 'ephemeral_90d')),
    source_of_record     text,
    CONSTRAINT temporal_events_valid_range CHECK (valid_to IS NULL OR valid_to >= valid_from),
    CONSTRAINT temporal_events_supersedes_not_self CHECK (supersedes_event_id IS NULL OR supersedes_event_id <> event_id),
    CONSTRAINT temporal_events_retraction_supersedes CHECK (NOT is_retraction OR supersedes_event_id IS NOT NULL)
);

CREATE INDEX IF NOT EXISTS temporal_events_valid_idx ON temporal_events (valid_from, valid_to);
CREATE INDEX IF NOT EXISTS temporal_events_recorded_idx ON temporal_events (recorded_at);
CREATE INDEX IF NOT EXISTS temporal_events_scale_idx ON temporal_events (scale_level);
CREATE INDEX IF NOT EXISTS temporal_events_subject_idx ON temporal_events (subject_type, subject_id);
CREATE INDEX IF NOT EXISTS temporal_events_supersedes_idx ON temporal_events (supersedes_event_id) WHERE supersedes_event_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS temporal_events_own_company_idx ON temporal_events (own_company_id);

CREATE TABLE IF NOT EXISTS indicators (
    obs_id               text PRIMARY KEY CHECK (obs_id ~ '^OBS-[0-9]{4}-[0-9]{4,}$'),
    indicator_id         text NOT NULL,
    indicator_name       text,
    scale_level          text NOT NULL CHECK (scale_level IN ('macro', 'meso', 'micro')),
    subject_id           text,
    value_numeric        numeric,
    value_text           text,
    unit                 text,
    currency             text CHECK (currency IS NULL OR currency ~ '^[A-Z]{3}$'),
    valid_from           timestamptz,
    valid_to             timestamptz,
    recorded_at          timestamptz NOT NULL DEFAULT now(),
    supersedes_obs_id    text REFERENCES indicators (obs_id),
    provenance_tier      text NOT NULL DEFAULT 'reported' CHECK (provenance_tier IN ('verified', 'reported', 'inferred')),
    own_company_id       text REFERENCES own_companies (id),
    country_code         text CHECK (country_code IS NULL OR country_code ~ '^[A-Z]{2}$'),
    sector               text,
    domain               text,
    industry             text,
    confidentiality_tier text NOT NULL DEFAULT 'Internal' CHECK (confidentiality_tier IN ('Public', 'Internal', 'Confidential-NDA', 'Restricted')),
    retention_class      text CHECK (retention_class IS NULL OR retention_class IN ('permanent', 'project_plus_5y', 'tender_plus_2y', 'ephemeral_90d')),
    source_of_record     text,
    CONSTRAINT indicators_has_value CHECK (value_numeric IS NOT NULL OR value_text IS NOT NULL),
    CONSTRAINT indicators_valid_range CHECK (valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from),
    CONSTRAINT indicators_supersedes_not_self CHECK (supersedes_obs_id IS NULL OR supersedes_obs_id <> obs_id)
);

CREATE INDEX IF NOT EXISTS indicators_indicator_idx ON indicators (indicator_id, subject_id, recorded_at);
CREATE INDEX IF NOT EXISTS indicators_valid_idx ON indicators (valid_from, valid_to);
CREATE INDEX IF NOT EXISTS indicators_recorded_idx ON indicators (recorded_at);
CREATE INDEX IF NOT EXISTS indicators_scale_idx ON indicators (scale_level);
CREATE INDEX IF NOT EXISTS indicators_supersedes_idx ON indicators (supersedes_obs_id) WHERE supersedes_obs_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS indicators_own_company_idx ON indicators (own_company_id);

-- Append-only guard for bitemporal history.
CREATE OR REPLACE FUNCTION reject_history_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION '% on % is not allowed: bitemporal history is append-only; append a new row with supersedes_event_id / supersedes_obs_id', TG_OP, TG_TABLE_NAME;
END
$$;

CREATE OR REPLACE TRIGGER temporal_events_append_only
    BEFORE UPDATE OR DELETE ON temporal_events
    FOR EACH ROW EXECUTE FUNCTION reject_history_mutation();

CREATE OR REPLACE TRIGGER indicators_append_only
    BEFORE UPDATE OR DELETE ON indicators
    FOR EACH ROW EXECUTE FUNCTION reject_history_mutation();

-- Forecasts (FCST-*): the prediction and factor_snapshot are written once; resolution
-- fills the outcome, error, and attribution columns and moves status to resolved/voided.
CREATE TABLE IF NOT EXISTS forecasts (
    forecast_id          text PRIMARY KEY CHECK (forecast_id ~ '^FCST-[0-9]{4}-[0-9]{4,}$'),
    title                text,
    subject_type         text NOT NULL CHECK (subject_type IN ('opportunity', 'demand', 'price', 'lead_time', 'budget', 'macro_indicator', 'custom')),
    subject_id           text NOT NULL,
    scale_level          text NOT NULL CHECK (scale_level IN ('macro', 'meso', 'micro')),
    prediction_type      text NOT NULL CHECK (prediction_type IN ('probability', 'point_and_interval', 'categorical', 'date_window')),
    made_at              timestamptz NOT NULL DEFAULT now(),
    horizon_days         integer CHECK (horizon_days IS NULL OR horizon_days >= 0),
    target_date          date,
    predicted_probability numeric CHECK (predicted_probability IS NULL OR predicted_probability BETWEEN 0 AND 1),
    predicted_value      numeric,
    lower_bound          numeric,
    upper_bound          numeric,
    predicted_label      text,
    predicted_date_from  date,
    predicted_date_to    date,
    unit                 text,
    currency             text CHECK (currency IS NULL OR currency ~ '^[A-Z]{3}$'),
    confidence_level     numeric NOT NULL CHECK (confidence_level BETWEEN 0 AND 1),
    factor_snapshot      jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(factor_snapshot) = 'array'),
    model_version        text NOT NULL,
    status               text NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'resolved', 'voided')),
    actual_numeric       numeric,
    actual_label         text,
    resolved_at          timestamptz,
    error_metric_name    text CHECK (error_metric_name IS NULL OR error_metric_name IN ('brier_score', 'mae', 'mape', 'log_loss', 'days_error', 'exact_match')),
    error_value          numeric,
    factor_attribution   jsonb CHECK (factor_attribution IS NULL OR jsonb_typeof(factor_attribution) = 'object'),
    own_company_id       text REFERENCES own_companies (id),
    country_code         text CHECK (country_code IS NULL OR country_code ~ '^[A-Z]{2}$'),
    sector               text,
    domain               text,
    industry             text,
    confidentiality_tier text NOT NULL DEFAULT 'Internal' CHECK (confidentiality_tier IN ('Public', 'Internal', 'Confidential-NDA', 'Restricted')),
    retention_class      text CHECK (retention_class IS NULL OR retention_class IN ('permanent', 'project_plus_5y', 'tender_plus_2y', 'ephemeral_90d')),
    version              integer NOT NULL DEFAULT 1,
    steward              text,
    source_of_record     text,
    verified_at          date,
    CONSTRAINT forecasts_horizon_or_target CHECK (horizon_days IS NOT NULL OR target_date IS NOT NULL),
    CONSTRAINT forecasts_bounds_order CHECK (lower_bound IS NULL OR upper_bound IS NULL OR lower_bound <= upper_bound),
    CONSTRAINT forecasts_date_window_order CHECK (predicted_date_from IS NULL OR predicted_date_to IS NULL OR predicted_date_from <= predicted_date_to),
    CONSTRAINT forecasts_probability_present CHECK (prediction_type <> 'probability' OR predicted_probability IS NOT NULL),
    CONSTRAINT forecasts_point_present CHECK (prediction_type <> 'point_and_interval' OR predicted_value IS NOT NULL),
    CONSTRAINT forecasts_label_present CHECK (prediction_type <> 'categorical' OR predicted_label IS NOT NULL),
    CONSTRAINT forecasts_window_present CHECK (prediction_type <> 'date_window' OR (predicted_date_from IS NOT NULL AND predicted_date_to IS NOT NULL)),
    CONSTRAINT forecasts_resolved_scored CHECK (status <> 'resolved' OR (resolved_at IS NOT NULL AND error_metric_name IS NOT NULL AND error_value IS NOT NULL))
);

CREATE INDEX IF NOT EXISTS forecasts_status_idx ON forecasts (status);
CREATE INDEX IF NOT EXISTS forecasts_subject_idx ON forecasts (subject_type, subject_id);
CREATE INDEX IF NOT EXISTS forecasts_scale_idx ON forecasts (scale_level);
CREATE INDEX IF NOT EXISTS forecasts_made_idx ON forecasts (made_at);
CREATE INDEX IF NOT EXISTS forecasts_target_idx ON forecasts (target_date);
CREATE INDEX IF NOT EXISTS forecasts_resolved_idx ON forecasts (resolved_at) WHERE resolved_at IS NOT NULL;
CREATE INDEX IF NOT EXISTS forecasts_own_company_idx ON forecasts (own_company_id);

-- Live-present views.
-- Current temporal events: not superseded by any later record, valid now, not a retraction.
DROP VIEW IF EXISTS v_current_temporal_events;
CREATE VIEW v_current_temporal_events AS
SELECT e.*
FROM temporal_events e
WHERE NOT EXISTS (SELECT 1 FROM temporal_events s WHERE s.supersedes_event_id = e.event_id)
  AND NOT e.is_retraction
  AND e.valid_from <= now()
  AND (e.valid_to IS NULL OR e.valid_to > now());

-- Latest non-superseded observation per indicator and subject.
DROP VIEW IF EXISTS v_latest_indicators;
CREATE VIEW v_latest_indicators AS
SELECT DISTINCT ON (i.indicator_id, coalesce(i.subject_id, ''), coalesce(i.own_company_id, '')) i.*
FROM indicators i
WHERE NOT EXISTS (SELECT 1 FROM indicators s WHERE s.supersedes_obs_id = i.obs_id)
ORDER BY i.indicator_id, coalesce(i.subject_id, ''), coalesce(i.own_company_id, ''),
         coalesce(i.valid_from, i.recorded_at) DESC, i.recorded_at DESC, i.obs_id DESC;

DROP VIEW IF EXISTS v_open_forecasts;
CREATE VIEW v_open_forecasts AS
SELECT f.*
FROM forecasts f
WHERE f.status = 'open';


-- ---------------------------------------------------------------------------
-- v10: 360-degree commercial intelligence.
--   * Upstream pre-solicitation opportunity stages: signal, hypothesis, pre_solicitation
--     (all existing status values kept), plus optional upstream provenance fields.
--   * Competitors on opportunities: competitor_ids (canonical org IDs) and competitors (details).
--   * Partnerability on supplier entities: partner_types and partnerability.
--   * Post-award intelligence: opportunity_awards (AWD-*) and view v_upcoming_renewals.
-- Safe to re-run. Columns and tables are added if missing; constraints are replaced only when needed.
-- ---------------------------------------------------------------------------

-- Upstream stages on opportunities.status. The old constraint is dropped only if it lacks 'signal'.
DO $$
DECLARE
    def text;
BEGIN
    SELECT pg_get_constraintdef(oid) INTO def
    FROM pg_constraint
    WHERE conname = 'opportunities_status_check' AND conrelid = 'opportunities'::regclass;
    IF def IS NOT NULL AND position('signal' in def) = 0 THEN
        ALTER TABLE opportunities DROP CONSTRAINT opportunities_status_check;
        def := NULL;
    END IF;
    IF def IS NULL THEN
        ALTER TABLE opportunities ADD CONSTRAINT opportunities_status_check
            CHECK (status IN ('signal', 'hypothesis', 'pre_solicitation', 'intake', 'qualifying', 'pursuing', 'submitted', 'won', 'lost', 'no_bid', 'cancelled'));
    END IF;
END
$$;

ALTER TABLE opportunities ADD COLUMN IF NOT EXISTS upstream_signal_type text;
ALTER TABLE opportunities ADD COLUMN IF NOT EXISTS programme_ref text;
ALTER TABLE opportunities ADD COLUMN IF NOT EXISTS hypothesis_rationale text;
ALTER TABLE opportunities ADD COLUMN IF NOT EXISTS hypothesis_provenance_tier text;
ALTER TABLE opportunities ADD COLUMN IF NOT EXISTS expected_solicitation_date date;
ALTER TABLE opportunities ADD COLUMN IF NOT EXISTS competitor_ids text[] NOT NULL DEFAULT '{}';
ALTER TABLE opportunities ADD COLUMN IF NOT EXISTS competitors jsonb NOT NULL DEFAULT '[]'::jsonb;

-- Partnerability on supplier entities (registry/suppliers.yaml, ENT-SUP-*).
ALTER TABLE entities ADD COLUMN IF NOT EXISTS partner_types text[] NOT NULL DEFAULT '{}';
ALTER TABLE entities ADD COLUMN IF NOT EXISTS partnerability jsonb;

DO $$
DECLARE
    c record;
BEGIN
    FOR c IN
        SELECT * FROM (VALUES
            ('opportunities', 'opportunities_upstream_signal_type_check', $def$CHECK (upstream_signal_type IS NULL OR upstream_signal_type IN ('need', 'programme', 'project', 'budget', 'approval', 'rfi_market_sounding', 'formal_solicitation', 'other'))$def$),
            ('opportunities', 'opportunities_hypothesis_provenance_check', $def$CHECK (hypothesis_provenance_tier IS NULL OR hypothesis_provenance_tier IN ('verified', 'reported', 'inferred'))$def$),
            ('opportunities', 'opportunities_competitors_array', $def$CHECK (jsonb_typeof(competitors) = 'array')$def$),
            ('entities', 'entities_partner_types_check', $def$CHECK (partner_types <@ ARRAY['oem', 'supplier', 'solution_provider', 'contractor', 'distributor', 'system_integrator', 'jv_partner', 'local_agent']::text[])$def$),
            ('entities', 'entities_partnerability_object', $def$CHECK (partnerability IS NULL OR jsonb_typeof(partnerability) = 'object')$def$)
        ) AS t(tbl, con, def)
    LOOP
        IF NOT EXISTS (
            SELECT 1 FROM pg_constraint
            WHERE conname = c.con AND conrelid = c.tbl::regclass
        ) THEN
            EXECUTE format('ALTER TABLE %I ADD CONSTRAINT %I %s', c.tbl, c.con, c.def);
        END IF;
    END LOOP;
END
$$;

CREATE INDEX IF NOT EXISTS opportunities_competitor_ids_idx ON opportunities USING gin (competitor_ids);
CREATE INDEX IF NOT EXISTS opportunities_upstream_signal_idx ON opportunities (upstream_signal_type) WHERE upstream_signal_type IS NOT NULL;
CREATE INDEX IF NOT EXISTS entities_partner_types_idx ON entities USING gin (partner_types);

-- Post-award records, for every tracked opportunity outcome (won, lost, no_bid, cancelled, withdrawn, pending).
CREATE TABLE IF NOT EXISTS opportunity_awards (
    award_id            text PRIMARY KEY CHECK (award_id ~ '^AWD-[0-9]{4}-[0-9]{4,}$'),
    opportunity_id      text NOT NULL REFERENCES opportunities (id),
    own_company_id      text REFERENCES own_companies (id),
    our_outcome         text NOT NULL DEFAULT 'pending' CHECK (our_outcome IN ('won', 'lost', 'no_bid', 'cancelled', 'withdrawn', 'pending')),
    winner_entity_id    text CHECK (winner_entity_id IS NULL OR winner_entity_id ~ '^(OWN|ENT-BUY|ENT-SUP)-[A-Z]{2}-[A-Z0-9-]+$'),
    winner_name_raw     text,
    awarded_value       numeric CHECK (awarded_value IS NULL OR awarded_value >= 0),
    currency            text CHECK (currency IS NULL OR currency ~ '^[A-Z]{3}$'),
    award_date          date,
    contract_start_date date,
    contract_end_date   date,
    renewal_window_date date,
    post_award_status   text NOT NULL DEFAULT 'unknown' CHECK (post_award_status IN ('active', 'delayed', 'extended', 'disputed', 'completed', 'terminated', 'unknown')),
    notes               text,
    source_ref          text,
    recorded_at         timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT opportunity_awards_contract_range CHECK (contract_start_date IS NULL OR contract_end_date IS NULL OR contract_end_date >= contract_start_date),
    CONSTRAINT opportunity_awards_value_currency CHECK (awarded_value IS NULL OR currency IS NOT NULL)
);

CREATE INDEX IF NOT EXISTS opportunity_awards_opportunity_idx ON opportunity_awards (opportunity_id);
CREATE INDEX IF NOT EXISTS opportunity_awards_own_company_idx ON opportunity_awards (own_company_id);
CREATE INDEX IF NOT EXISTS opportunity_awards_outcome_idx ON opportunity_awards (our_outcome);
CREATE INDEX IF NOT EXISTS opportunity_awards_winner_idx ON opportunity_awards (winner_entity_id) WHERE winner_entity_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS opportunity_awards_renewal_idx ON opportunity_awards (renewal_window_date) WHERE renewal_window_date IS NOT NULL;
CREATE INDEX IF NOT EXISTS opportunity_awards_contract_end_idx ON opportunity_awards (contract_end_date) WHERE contract_end_date IS NOT NULL;

-- Awards whose renewal window or contract end is today or later, excluding terminated contracts.
-- Feeds future pre-solicitation signals and hypotheses (policies/intake-workflow.md).
DROP VIEW IF EXISTS v_upcoming_renewals;
CREATE VIEW v_upcoming_renewals AS
SELECT a.*,
       LEAST(coalesce(a.renewal_window_date, a.contract_end_date), coalesce(a.contract_end_date, a.renewal_window_date)) AS next_renewal_date
FROM opportunity_awards a
WHERE a.post_award_status <> 'terminated'
  AND (a.renewal_window_date >= current_date OR a.contract_end_date >= current_date);

-- ---------------------------------------------------------------------------
-- v11: missing columns, tenant Row-Level Security, and security_invoker views.
-- Safe to re-run. Columns are added if missing. Policies are dropped and recreated.
--
-- Legacy v11 tenant GUC notes superseded by authenticated login policy below.
-- Owner logins access consolidated company-attributed records; scoped service logins
-- access only their assigned company. Unmapped logins fail closed.
-- ---------------------------------------------------------------------------

ALTER TABLE opportunity_awards ADD COLUMN IF NOT EXISTS confidentiality_tier text NOT NULL DEFAULT 'Internal' CHECK (confidentiality_tier IN ('Public', 'Internal', 'Confidential-NDA', 'Restricted'));
ALTER TABLE opportunity_awards ADD COLUMN IF NOT EXISTS retention_class text CHECK (retention_class IS NULL OR retention_class IN ('permanent', 'project_plus_5y', 'tender_plus_2y', 'ephemeral_90d'));

ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS content_state text NOT NULL DEFAULT 'active' CHECK (content_state IN ('draft', 'reviewed', 'active', 'superseded', 'archived'));
ALTER TABLE intelligence_notes ADD COLUMN IF NOT EXISTS steward text;

ALTER TABLE opportunities ADD COLUMN IF NOT EXISTS lots jsonb NOT NULL DEFAULT '[]'::jsonb;
ALTER TABLE opportunities ADD COLUMN IF NOT EXISTS decision_ids text[] NOT NULL DEFAULT '{}';

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'opportunities_lots_array' AND conrelid = 'opportunities'::regclass
    ) THEN
        ALTER TABLE opportunities ADD CONSTRAINT opportunities_lots_array CHECK (jsonb_typeof(lots) = 'array');
    END IF;
END
$$;

ALTER TABLE temporal_events ADD COLUMN IF NOT EXISTS notes text;
ALTER TABLE indicators      ADD COLUMN IF NOT EXISTS notes text;
ALTER TABLE forecasts       ADD COLUMN IF NOT EXISTS notes text;

-- Row-Level Security on tenant-scoped tables.
ALTER TABLE opportunities      ENABLE ROW LEVEL SECURITY;
ALTER TABLE opportunities      FORCE  ROW LEVEL SECURITY;
ALTER TABLE decisions          ENABLE ROW LEVEL SECURITY;
ALTER TABLE decisions          FORCE  ROW LEVEL SECURITY;
ALTER TABLE projects           ENABLE ROW LEVEL SECURITY;
ALTER TABLE projects           FORCE  ROW LEVEL SECURITY;
ALTER TABLE intelligence_notes ENABLE ROW LEVEL SECURITY;
ALTER TABLE intelligence_notes FORCE  ROW LEVEL SECURITY;
ALTER TABLE temporal_events    ENABLE ROW LEVEL SECURITY;
ALTER TABLE temporal_events    FORCE  ROW LEVEL SECURITY;
ALTER TABLE indicators         ENABLE ROW LEVEL SECURITY;
ALTER TABLE indicators         FORCE  ROW LEVEL SECURITY;
ALTER TABLE forecasts          ENABLE ROW LEVEL SECURITY;
ALTER TABLE forecasts          FORCE  ROW LEVEL SECURITY;
ALTER TABLE opportunity_awards ENABLE ROW LEVEL SECURITY;
ALTER TABLE opportunity_awards FORCE  ROW LEVEL SECURITY;

-- v15: authenticated owner login and scoped service logins; never trust a client-set GUC.
-- Owner login is a native database login designated by the owner, not a company tenant.
CREATE SCHEMA IF NOT EXISTS oih_security;
REVOKE ALL ON SCHEMA oih_security FROM PUBLIC;
GRANT USAGE ON SCHEMA oih_security TO PUBLIC;
CREATE TABLE IF NOT EXISTS oih_security.login_scope (
    login_name name PRIMARY KEY,
    company_id text NOT NULL REFERENCES public.own_companies(id)
);
REVOKE ALL ON oih_security.login_scope FROM PUBLIC;
CREATE TABLE IF NOT EXISTS oih_security.owner_logins (
    login_name name PRIMARY KEY
);
REVOKE ALL ON oih_security.owner_logins FROM PUBLIC;
CREATE OR REPLACE FUNCTION oih_security.is_owner()
RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER
SET search_path = pg_catalog
AS $fn$ SELECT EXISTS (SELECT 1 FROM oih_security.owner_logins WHERE login_name = session_user) $fn$;
REVOKE ALL ON FUNCTION oih_security.is_owner() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION oih_security.is_owner() TO PUBLIC;
CREATE OR REPLACE FUNCTION oih_security.company_id()
RETURNS text LANGUAGE sql STABLE SECURITY DEFINER
SET search_path = pg_catalog
AS $$ SELECT company_id FROM oih_security.login_scope WHERE login_name = session_user $$;
REVOKE ALL ON FUNCTION oih_security.company_id() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION oih_security.company_id() TO PUBLIC;

DROP POLICY IF EXISTS tenant_isolation ON opportunities;
CREATE POLICY tenant_isolation ON opportunities
    USING (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_id = oih_security.company_id()))
    )
    WITH CHECK (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_id = oih_security.company_id()))
    );

DROP POLICY IF EXISTS tenant_isolation ON decisions;
CREATE POLICY tenant_isolation ON decisions
    USING (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_id = oih_security.company_id()))
    )
    WITH CHECK (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_id = oih_security.company_id()))
    );

DROP POLICY IF EXISTS tenant_isolation ON projects;
CREATE POLICY tenant_isolation ON projects
    USING (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_id = oih_security.company_id()))
    )
    WITH CHECK (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_id = oih_security.company_id()))
    );

-- intelligence_notes scopes companies with the array own_company_ids.
DROP POLICY IF EXISTS tenant_isolation ON intelligence_notes;
CREATE POLICY tenant_isolation ON intelligence_notes
    USING (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_ids = ARRAY[oih_security.company_id()]))
    )
    WITH CHECK (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_ids = ARRAY[oih_security.company_id()]))
    );

DROP POLICY IF EXISTS tenant_isolation ON temporal_events;
CREATE POLICY tenant_isolation ON temporal_events
    USING (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_id = oih_security.company_id()))
    )
    WITH CHECK (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_id = oih_security.company_id()))
    );

-- indicators is tenant-scoped too and feeds v_latest_indicators.
DROP POLICY IF EXISTS tenant_isolation ON indicators;
CREATE POLICY tenant_isolation ON indicators
    USING (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_id = oih_security.company_id()))
    )
    WITH CHECK (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_id = oih_security.company_id()))
    );

DROP POLICY IF EXISTS tenant_isolation ON forecasts;
CREATE POLICY tenant_isolation ON forecasts
    USING (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_id = oih_security.company_id()))
    )
    WITH CHECK (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_id = oih_security.company_id()))
    );

DROP POLICY IF EXISTS tenant_isolation ON opportunity_awards;
CREATE POLICY tenant_isolation ON opportunity_awards
    USING (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_id = oih_security.company_id()))
    )
    WITH CHECK (
        (oih_security.is_owner() OR (oih_security.company_id() IS NOT NULL
             AND own_company_id = oih_security.company_id()))
    );

-- Additional tenant-owned tables: unscoped rows are administrator-only.
ALTER TABLE public.own_companies ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.own_companies FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_scope ON public.own_companies;
CREATE POLICY tenant_scope ON public.own_companies USING (oih_security.is_owner() OR id = oih_security.company_id()) WITH CHECK (oih_security.is_owner() OR id = oih_security.company_id());
ALTER TABLE public.entity_edges ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.entity_edges FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_scope ON public.entity_edges;
CREATE POLICY tenant_scope ON public.entity_edges USING (oih_security.is_owner() OR own_company_id = oih_security.company_id()) WITH CHECK (oih_security.is_owner() OR own_company_id = oih_security.company_id());
ALTER TABLE public.telemetry_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.telemetry_runs FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_scope ON public.telemetry_runs;
CREATE POLICY tenant_scope ON public.telemetry_runs USING (oih_security.is_owner() OR own_company_id = oih_security.company_id()) WITH CHECK (oih_security.is_owner() OR own_company_id = oih_security.company_id());
ALTER TABLE public.party_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.party_roles FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_scope ON public.party_roles;
CREATE POLICY tenant_scope ON public.party_roles USING (oih_security.is_owner() OR own_company_id = oih_security.company_id()) WITH CHECK (oih_security.is_owner() OR own_company_id = oih_security.company_id());

-- Views are recreated with explicit column lists (so re-runs stay idempotent after columns
-- are added) and security_invoker = true: they run with the caller's permissions, so the
-- caller's RLS policies apply (PostgreSQL 15+). Nothing depends on these views.
DROP VIEW IF EXISTS v_current_temporal_events;
CREATE VIEW v_current_temporal_events WITH (security_invoker = true) AS
SELECT e.event_id, e.scale_level, e.event_type, e.subject_type, e.subject_id, e.related_ids,
       e.title, e.summary, e.valid_from, e.valid_to, e.recorded_at, e.supersedes_event_id,
       e.is_retraction, e.provenance_tier, e.own_company_id, e.country_code, e.sector,
       e.domain, e.industry, e.confidentiality_tier, e.retention_class, e.source_of_record,
       e.notes
FROM temporal_events e
WHERE NOT EXISTS (SELECT 1 FROM temporal_events s WHERE s.supersedes_event_id = e.event_id)
  AND NOT e.is_retraction
  AND e.valid_from <= now()
  AND (e.valid_to IS NULL OR e.valid_to > now());

DROP VIEW IF EXISTS v_latest_indicators;
CREATE VIEW v_latest_indicators WITH (security_invoker = true) AS
SELECT DISTINCT ON (i.indicator_id, coalesce(i.subject_id, ''), coalesce(i.own_company_id, ''))
       i.obs_id, i.indicator_id, i.indicator_name, i.scale_level, i.subject_id, i.value_numeric,
       i.value_text, i.unit, i.currency, i.valid_from, i.valid_to, i.recorded_at,
       i.supersedes_obs_id, i.provenance_tier, i.own_company_id, i.country_code, i.sector,
       i.domain, i.industry, i.confidentiality_tier, i.retention_class, i.source_of_record,
       i.notes
FROM indicators i
WHERE NOT EXISTS (SELECT 1 FROM indicators s WHERE s.supersedes_obs_id = i.obs_id)
ORDER BY i.indicator_id, coalesce(i.subject_id, ''), coalesce(i.own_company_id, ''),
         coalesce(i.valid_from, i.recorded_at) DESC, i.recorded_at DESC, i.obs_id DESC;

DROP VIEW IF EXISTS v_open_forecasts;
CREATE VIEW v_open_forecasts WITH (security_invoker = true) AS
SELECT f.forecast_id, f.title, f.subject_type, f.subject_id, f.scale_level, f.prediction_type,
       f.made_at, f.horizon_days, f.target_date, f.predicted_probability, f.predicted_value,
       f.lower_bound, f.upper_bound, f.predicted_label, f.predicted_date_from, f.predicted_date_to,
       f.unit, f.currency, f.confidence_level, f.factor_snapshot, f.model_version, f.status,
       f.actual_numeric, f.actual_label, f.resolved_at, f.error_metric_name, f.error_value,
       f.factor_attribution, f.own_company_id, f.country_code, f.sector, f.domain, f.industry,
       f.confidentiality_tier, f.retention_class, f.version, f.steward, f.source_of_record,
       f.verified_at, f.notes
FROM forecasts f
WHERE f.status = 'open';

DROP VIEW IF EXISTS v_upcoming_renewals;
CREATE VIEW v_upcoming_renewals WITH (security_invoker = true) AS
SELECT a.award_id, a.opportunity_id, a.own_company_id, a.our_outcome, a.winner_entity_id,
       a.winner_name_raw, a.awarded_value, a.currency, a.award_date, a.contract_start_date,
       a.contract_end_date, a.renewal_window_date, a.post_award_status, a.notes, a.source_ref,
       a.recorded_at, a.confidentiality_tier, a.retention_class,
       LEAST(coalesce(a.renewal_window_date, a.contract_end_date), coalesce(a.contract_end_date, a.renewal_window_date)) AS next_renewal_date
FROM opportunity_awards a
WHERE a.post_award_status <> 'terminated'
  AND (a.renewal_window_date >= current_date OR a.contract_end_date >= current_date);
-- ---------------------------------------------------------------------------
-- v12: embedding metadata and decision exception logging.
-- Safe to re-run: ADD COLUMN IF NOT EXISTS; the decision_type check is replaced
-- only when it does not yet allow the new values.
--   * embedding_model / embedding_dim: which model produced a row's embedding and
--     its dimension. Compare vectors only when both match (frameworks/retrieval-protocol.md).
--   * decisions.exception_reason: why a rule was departed from when decision_type = 'exception'.
--   * decisions.decision_type also allows 'standard' and 'policy'.
-- ---------------------------------------------------------------------------
ALTER TABLE entities            ADD COLUMN IF NOT EXISTS embedding_model text;
ALTER TABLE entities            ADD COLUMN IF NOT EXISTS embedding_dim integer;
ALTER TABLE opportunities       ADD COLUMN IF NOT EXISTS embedding_model text;
ALTER TABLE opportunities       ADD COLUMN IF NOT EXISTS embedding_dim integer;
ALTER TABLE intelligence_notes  ADD COLUMN IF NOT EXISTS embedding_model text;
ALTER TABLE intelligence_notes  ADD COLUMN IF NOT EXISTS embedding_dim integer;
ALTER TABLE decisions           ADD COLUMN IF NOT EXISTS exception_reason text;

DO $$
DECLARE
    c record;
BEGIN
    FOR c IN
        SELECT conname, pg_get_constraintdef(oid) AS def
        FROM pg_constraint
        WHERE conrelid = 'decisions'::regclass AND contype = 'c'
          AND pg_get_constraintdef(oid) LIKE '%decision_type%'
    LOOP
        IF c.def NOT LIKE '%''standard''%' THEN
            EXECUTE format('ALTER TABLE decisions DROP CONSTRAINT %I', c.conname);
        END IF;
    END LOOP;
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'decisions'::regclass AND contype = 'c'
          AND pg_get_constraintdef(oid) LIKE '%decision_type%'
    ) THEN
        ALTER TABLE decisions ADD CONSTRAINT decisions_decision_type_check
            CHECK (decision_type IN ('bid', 'no_bid', 'pursue', 'drop', 'supplier_select', 'commitment', 'approval', 'exception', 'policy_change', 'other', 'standard', 'policy'));
    END IF;
END $$;

-- ---------------------------------------------------------------------------
-- v13: product classification codes and global classification reference tables.
-- Safe to re-run: ADD COLUMN IF NOT EXISTS, CREATE TABLE/INDEX IF NOT EXISTS.
--   * entities.product_codes: international product codes (HS 2022, CPC 2.1, ...)
--     mirrored from registry/products.yaml.
--   * ref_classification_codes / ref_classification_crosswalks: global, non-tenant
--     reference data (no row-level security); written only by admin/migration roles.
-- ---------------------------------------------------------------------------
ALTER TABLE entities ADD COLUMN IF NOT EXISTS product_codes jsonb NOT NULL DEFAULT '{}'::jsonb;
CREATE INDEX IF NOT EXISTS idx_entities_product_codes ON entities USING gin (product_codes);

CREATE TABLE IF NOT EXISTS ref_classification_codes (
    standard_code  text NOT NULL,          -- e.g. ISIC_REV4, HS_2022, CPC_V21, UNSPSC, CPV
    code           text NOT NULL,
    parent_code    text,
    level_rank     smallint NOT NULL,      -- 1 = section, 2 = division/chapter, 3 = group/heading, 4 = class/subheading
    level_name     text NOT NULL,
    title          text NOT NULL,
    description    text,
    edition        text NOT NULL,
    is_active      boolean NOT NULL DEFAULT true,
    metadata       jsonb NOT NULL DEFAULT '{}'::jsonb,
    PRIMARY KEY (standard_code, code)
);
CREATE INDEX IF NOT EXISTS idx_ref_classification_parent ON ref_classification_codes (standard_code, parent_code);
CREATE INDEX IF NOT EXISTS idx_ref_classification_level ON ref_classification_codes (standard_code, level_rank);
CREATE INDEX IF NOT EXISTS idx_ref_classification_title_trgm ON ref_classification_codes USING gin (title gin_trgm_ops);

CREATE TABLE IF NOT EXISTS ref_classification_crosswalks (
    source_standard text NOT NULL,
    source_code     text NOT NULL,
    target_standard text NOT NULL,
    target_code     text NOT NULL,
    mapping_type    text NOT NULL CHECK (mapping_type IN ('exact', 'approximate', 'broader', 'narrower', 'split', 'merge')),
    notes           text,
    PRIMARY KEY (source_standard, source_code, target_standard, target_code),
    FOREIGN KEY (source_standard, source_code) REFERENCES ref_classification_codes (standard_code, code),
    FOREIGN KEY (target_standard, target_code) REFERENCES ref_classification_codes (standard_code, code)
);

COMMIT;

-- Vector index guidance (do NOT create at scaffold time):
--   Up to ~20k rows: no vector index; use exact search, e.g.
--     SELECT id, embedding <=> $1 AS distance FROM intelligence_notes
--     WHERE embedding IS NOT NULL
--       AND (country_code = $2 OR $2 IS NULL)
--     ORDER BY distance LIMIT 10;
--   Past ~50k rows: fix the dimension (ALTER COLUMN embedding TYPE vector(N)) and add
--     CREATE INDEX ... USING hnsw (embedding vector_cosine_ops);
--   Skip IVF-PQ and DiskANN.
