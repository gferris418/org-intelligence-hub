-- PHA-88: additive contextual identity persistence rehearsal on v15.
-- Git remains authoritative; do not apply to live Neon without PHA-89 approval.
-- No legacy table, role, grant, RLS policy or production data is changed.
BEGIN;
CREATE SCHEMA IF NOT EXISTS oih_context;
REVOKE ALL ON SCHEMA oih_context FROM PUBLIC;

CREATE TABLE IF NOT EXISTS oih_context.nodes (
    uid text PRIMARY KEY CHECK (uid ~ '^OIH-[0-9]{10}-[A-Z]+-[A-Z0-9]+-[A-Z0-9]+(-[A-Z0-9]+)*$'),
    serial bigint GENERATED ALWAYS AS (substring(uid from 5 for 10)::bigint) STORED UNIQUE CHECK (serial > 0),
    kind text NOT NULL,
    name text CHECK (name IS NULL OR btrim(name) <> ''),
    source_ref text NOT NULL CHECK (btrim(source_ref) <> ''),
    parent_uid text REFERENCES oih_context.nodes(uid),
    function_uid text REFERENCES oih_context.nodes(uid),
    definition_uid text REFERENCES oih_context.nodes(uid),
    accountable_party_uid text REFERENCES oih_context.nodes(uid),
    context_kind text,
    CHECK (CASE kind
      WHEN 'organization' THEN split_part(uid,'-',3) IN ('OWN','BUY','SUP','ORG')
      WHEN 'person' THEN split_part(uid,'-',3) = 'PER'
      WHEN 'unit' THEN split_part(uid,'-',3) = 'UNIT'
      WHEN 'position' THEN split_part(uid,'-',3) = 'POST'
      WHEN 'function' THEN split_part(uid,'-',3) = 'FUNC'
      WHEN 'agent_definition' THEN split_part(uid,'-',3) = 'AGT'
      WHEN 'software_agent' THEN split_part(uid,'-',3) = 'INS'
      WHEN 'context' THEN split_part(uid,'-',3) = 'CTX'
      WHEN 'role_definition' THEN split_part(uid,'-',3) = 'RLD'
      WHEN 'assignment' THEN split_part(uid,'-',3) = 'ROLE'
      WHEN 'revision' THEN split_part(uid,'-',3) = 'REV'
      ELSE false END),
    CHECK ((kind IN ('unit','position')) = (parent_uid IS NOT NULL)),
    CHECK ((kind='unit' AND function_uid IS NOT NULL) OR kind='position'
        OR (kind NOT IN ('unit','position') AND function_uid IS NULL)),
    CHECK ((kind='software_agent') = (definition_uid IS NOT NULL)),
    CHECK ((kind='software_agent') = (accountable_party_uid IS NOT NULL)),
    CHECK ((kind='context') = (context_kind IS NOT NULL)),
    CHECK (context_kind IS NULL OR context_kind IN ('contract','tender','lot','project','workflow','activity','relationship','opportunity'))
);

CREATE TABLE IF NOT EXISTS oih_context.aliases (
    alias text PRIMARY KEY CHECK (btrim(alias) <> '' AND alias !~ '^OIH-'),
    node_uid text NOT NULL REFERENCES oih_context.nodes(uid),
    UNIQUE (alias,node_uid)
);

CREATE TABLE IF NOT EXISTS oih_context.company_scopes (
    company_uid text PRIMARY KEY REFERENCES oih_context.nodes(uid),
    native_id text NOT NULL UNIQUE REFERENCES public.own_companies(id),
    FOREIGN KEY (native_id,company_uid) REFERENCES oih_context.aliases(alias,node_uid)
);

CREATE TABLE IF NOT EXISTS oih_context.role_definitions (
    role_uid text PRIMARY KEY REFERENCES oih_context.nodes(uid),
    role_code text NOT NULL UNIQUE CHECK (role_code ~ '^RLD-[A-Z0-9]+(-[A-Z0-9]+)*$'),
    subject_kinds text[] NOT NULL CHECK (cardinality(subject_kinds) > 0 AND array_position(subject_kinds,NULL) IS NULL
        AND subject_kinds <@ ARRAY['organization','unit','person','software_agent']::text[]),
    scope_kinds text[] NOT NULL CHECK (cardinality(scope_kinds) > 0 AND array_position(scope_kinds,NULL) IS NULL
        AND scope_kinds <@ ARRAY['organization','unit','position','context']::text[]),
    FOREIGN KEY (role_code,role_uid) REFERENCES oih_context.aliases(alias,node_uid),
    CHECK (role_code NOT IN ('RLD-BUYER','RLD-SUPPLIER','RLD-CUSTOMER','RLD-PARTNER','RLD-COMPETITOR',
        'RLD-MANUFACTURER','RLD-DISTRIBUTOR','RLD-TENDERER','RLD-LOCAL-AGENT')
        OR (subject_kinds <@ ARRAY['organization','unit','person']::text[] AND scope_kinds=ARRAY['context']::text[]))
);

CREATE TABLE IF NOT EXISTS oih_context.role_assignments (
    assignment_uid text PRIMARY KEY REFERENCES oih_context.nodes(uid),
    subject_uid text NOT NULL REFERENCES oih_context.nodes(uid),
    role_uid text NOT NULL REFERENCES oih_context.role_definitions(role_uid),
    scope_uid text NOT NULL REFERENCES oih_context.nodes(uid),
    counterparty_uid text REFERENCES oih_context.nodes(uid),
    own_company_uid text REFERENCES oih_context.company_scopes(company_uid)
);
CREATE INDEX IF NOT EXISTS ctx_assignments_subject ON oih_context.role_assignments(subject_uid,own_company_uid);

CREATE TABLE IF NOT EXISTS oih_context.role_revisions (
    revision_uid text PRIMARY KEY REFERENCES oih_context.nodes(uid),
    assignment_uid text NOT NULL REFERENCES oih_context.role_assignments(assignment_uid),
    revision_no integer NOT NULL CHECK (revision_no > 0),
    valid_from date NOT NULL CHECK (isfinite(valid_from)),
    valid_to date CHECK (valid_to IS NULL OR (isfinite(valid_to) AND valid_to > valid_from)),
    recorded_at timestamptz NOT NULL CHECK (isfinite(recorded_at)),
    status text NOT NULL CHECK (status IN ('candidate','confirmed','retracted')),
    evidence_ref text NOT NULL CHECK (btrim(evidence_ref) <> ''),
    UNIQUE (assignment_uid,revision_no)
);
CREATE INDEX IF NOT EXISTS ctx_revisions_known ON oih_context.role_revisions(assignment_uid,recorded_at DESC);

CREATE OR REPLACE FUNCTION oih_context.require_kind(p_uid text,p_kinds text[])
RETURNS void LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog AS $fn$
DECLARE actual text;
BEGIN
 SELECT n.kind INTO actual FROM oih_context.nodes n WHERE n.uid=p_uid;
 IF actual IS NULL OR p_kinds IS NULL OR NOT (actual=ANY(p_kinds)) THEN
  RAISE EXCEPTION 'unknown or incompatible contextual identity: %',p_uid USING ERRCODE='23514';
 END IF;
END $fn$;

CREATE OR REPLACE FUNCTION oih_context.check_node()
RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog AS $fn$
BEGIN
 -- References must already exist. With immutable nodes this prevents parent cycles.
 IF NEW.parent_uid IS NOT NULL THEN
  PERFORM oih_context.require_kind(NEW.parent_uid,ARRAY['organization','unit']);
 END IF;
 IF NEW.function_uid IS NOT NULL THEN
  PERFORM oih_context.require_kind(NEW.function_uid,ARRAY['function']);
 END IF;
 IF NEW.definition_uid IS NOT NULL THEN
  PERFORM oih_context.require_kind(NEW.definition_uid,ARRAY['agent_definition']);
 END IF;
 IF NEW.accountable_party_uid IS NOT NULL THEN
  PERFORM oih_context.require_kind(NEW.accountable_party_uid,ARRAY['organization','person']);
 END IF;
 RETURN NEW;
END $fn$;

CREATE OR REPLACE FUNCTION oih_context.check_company_scope()
RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog AS $fn$
BEGIN
 PERFORM oih_context.require_kind(NEW.company_uid,ARRAY['organization']);
 RETURN NEW;
END $fn$;

CREATE OR REPLACE FUNCTION oih_context.check_role_definition()
RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog AS $fn$
BEGIN
 PERFORM oih_context.require_kind(NEW.role_uid,ARRAY['role_definition']);
 RETURN NEW;
END $fn$;

CREATE OR REPLACE FUNCTION oih_context.check_assignment()
RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog AS $fn$
DECLARE subjects text[]; scopes text[];
BEGIN
 PERFORM oih_context.require_kind(NEW.assignment_uid,ARRAY['assignment']);
 SELECT d.subject_kinds,d.scope_kinds INTO subjects,scopes
 FROM oih_context.role_definitions d WHERE d.role_uid=NEW.role_uid;
 PERFORM oih_context.require_kind(NEW.subject_uid,subjects);
 PERFORM oih_context.require_kind(NEW.scope_uid,scopes);
 IF NEW.counterparty_uid IS NOT NULL THEN
  PERFORM oih_context.require_kind(NEW.counterparty_uid,ARRAY['organization','unit','person']);
 END IF;
 RETURN NEW;
END $fn$;

CREATE OR REPLACE FUNCTION oih_context.check_revision()
RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog AS $fn$
DECLARE prev_no integer; prev_time timestamptz;
BEGIN
 PERFORM oih_context.require_kind(NEW.revision_uid,ARRAY['revision']);
 -- Serialize append operations for the same assignment.
 PERFORM 1 FROM oih_context.role_assignments a WHERE a.assignment_uid=NEW.assignment_uid FOR UPDATE;
 IF NOT FOUND THEN
  RAISE EXCEPTION 'unknown assignment' USING ERRCODE='23514';
 END IF;
 SELECT r.revision_no,r.recorded_at INTO prev_no,prev_time
 FROM oih_context.role_revisions r WHERE r.assignment_uid=NEW.assignment_uid
 ORDER BY r.revision_no DESC LIMIT 1;
 IF NEW.revision_no<>coalesce(prev_no,0)+1 OR (prev_time IS NOT NULL AND NEW.recorded_at<=prev_time) THEN
  RAISE EXCEPTION 'revision must append in strictly increasing order' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $fn$;

CREATE OR REPLACE FUNCTION oih_context.reject_mutation()
RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog AS $fn$
BEGIN
 RAISE EXCEPTION 'contextual identity records are immutable in this migration; append revisions or review a migration' USING ERRCODE='23514';
END $fn$;

DO $ddl$
DECLARE item record;
BEGIN
 FOR item IN SELECT * FROM (VALUES
  ('nodes','check_node'),('company_scopes','check_company_scope'),
  ('role_definitions','check_role_definition'),('role_assignments','check_assignment'),
  ('role_revisions','check_revision')) AS t(tab,fn)
 LOOP
  EXECUTE format('DROP TRIGGER IF EXISTS check_insert ON oih_context.%I',item.tab);
  EXECUTE format('CREATE TRIGGER check_insert BEFORE INSERT ON oih_context.%I FOR EACH ROW EXECUTE FUNCTION oih_context.%I()',item.tab,item.fn);
 END LOOP;
 FOR item IN SELECT unnest(ARRAY['nodes','aliases','company_scopes','role_definitions','role_assignments','role_revisions']) AS tab
 LOOP
  EXECUTE format('DROP TRIGGER IF EXISTS immutable_record ON oih_context.%I',item.tab);
  EXECUTE format('CREATE TRIGGER immutable_record BEFORE UPDATE OR DELETE ON oih_context.%I FOR EACH ROW EXECUTE FUNCTION oih_context.reject_mutation()',item.tab);
 END LOOP;
END $ddl$;

CREATE OR REPLACE FUNCTION oih_context.roles_as_of(
    p_subject_uid text,p_valid_on date,p_known_at timestamptz,p_own_company_uid text DEFAULT NULL
) RETURNS TABLE (
    assignment_uid text,subject_uid text,role_uid text,scope_uid text,counterparty_uid text,
    own_company_uid text,revision_uid text,revision_no integer,valid_from date,valid_to date,
    recorded_at timestamptz,evidence_ref text
) LANGUAGE sql STABLE SECURITY INVOKER SET search_path=pg_catalog AS $fn$
 WITH latest AS (
  SELECT DISTINCT ON (r.assignment_uid) r.*
  FROM oih_context.role_revisions r
  JOIN oih_context.role_assignments a ON a.assignment_uid=r.assignment_uid
  WHERE r.recorded_at<=p_known_at
    AND (p_subject_uid IS NULL OR a.subject_uid=p_subject_uid)
    AND (p_own_company_uid IS NULL OR a.own_company_uid=p_own_company_uid)
  ORDER BY r.assignment_uid,r.revision_no DESC
 )
 SELECT a.assignment_uid,a.subject_uid,a.role_uid,a.scope_uid,a.counterparty_uid,
        a.own_company_uid,l.revision_uid,l.revision_no,l.valid_from,l.valid_to,l.recorded_at,l.evidence_ref
 FROM latest l JOIN oih_context.role_assignments a ON a.assignment_uid=l.assignment_uid
 WHERE l.status='confirmed' AND l.valid_from<=p_valid_on
   AND (l.valid_to IS NULL OR p_valid_on<l.valid_to)
 ORDER BY a.assignment_uid
$fn$;

CREATE OR REPLACE VIEW oih_context.current_roles WITH (security_invoker=true) AS
 SELECT * FROM oih_context.roles_as_of(NULL::text,current_date,statement_timestamp(),NULL::text);

-- Reference-only compatibility: historical ID prefixes never imply current business roles.
CREATE OR REPLACE VIEW oih_context.legacy_organization_refs WITH (security_invoker=true) AS
 SELECT a.alias AS native_id,n.uid AS organization_uid
 FROM oih_context.aliases a JOIN oih_context.nodes n ON n.uid=a.node_uid
 WHERE n.kind='organization' AND a.alias ~ '^(OWN|ENT-BUY|ENT-SUP)-';

-- Isolated staging schema: no PUBLIC access or execution. No new production grants.
REVOKE ALL ON ALL TABLES IN SCHEMA oih_context FROM PUBLIC;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA oih_context FROM PUBLIC;
COMMIT;
