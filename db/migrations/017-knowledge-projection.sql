-- PHA-99: additive query projection, after migration 016. Git remains canonical.
-- Apply only in a disposable rehearsal until owner-approved production cutover.
BEGIN;
CREATE SCHEMA IF NOT EXISTS oih_knowledge;
REVOKE ALL ON SCHEMA oih_knowledge FROM PUBLIC;
CREATE TABLE IF NOT EXISTS oih_knowledge.sources (
 source_uid text PRIMARY KEY CHECK (split_part(source_uid,'-',3)='EVD'),
 id text NOT NULL UNIQUE,
 url text NOT NULL UNIQUE CHECK (url LIKE 'https://%'),
 title text NOT NULL, publisher text NOT NULL,
 source_date date, date_kind text NOT NULL CHECK (date_kind IN ('published','updated','enacted','unknown')),
 CHECK ((source_date IS NULL) = (date_kind='unknown'))
);
CREATE TABLE IF NOT EXISTS oih_knowledge.objects (
 uid text PRIMARY KEY,
 node_uid text UNIQUE REFERENCES oih_context.nodes(uid),
 kind text NOT NULL,
 label text,
 label_source_uid text REFERENCES oih_knowledge.sources(source_uid),
 source_locator text NOT NULL UNIQUE,
 CHECK (node_uid IS NULL OR node_uid=uid),
 CHECK (node_uid IS NOT NULL OR kind IN ('sector','domain','industry','economic_activity_code','occupation_code','government_function_code')),
 CHECK (label_source_uid IS NULL OR label IS NOT NULL)
);
CREATE TABLE IF NOT EXISTS oih_knowledge.reference_codes (
 code_uid text PRIMARY KEY REFERENCES oih_knowledge.objects(uid),
 id text NOT NULL UNIQUE, standard_code text NOT NULL,
 standard_uid text NOT NULL CHECK (split_part(standard_uid,'-',3)='STD'),
 code text NOT NULL, label text NOT NULL, level text NOT NULL,
 source_url text NOT NULL CHECK (source_url LIKE 'https://%'),
 verified_on date NOT NULL,
 UNIQUE(standard_code,code),
 CHECK (standard_code IN ('ISIC_REV5','ISCO_08','COFOG_1999')),
 CHECK (id=standard_code||':'||code)
);
CREATE TABLE IF NOT EXISTS oih_knowledge.assertions (
 assertion_uid text PRIMARY KEY CHECK (split_part(assertion_uid,'-',3)='INT'),
 id text NOT NULL UNIQUE,
 subject_uid text NOT NULL REFERENCES oih_knowledge.objects(uid),
 predicate text NOT NULL CHECK (predicate IN ('sector_participation','government_mandate','professional_function','economic_activity','occupation_classification','government_function_classification')),
 object_uid text NOT NULL REFERENCES oih_knowledge.objects(uid),
 qualifiers jsonb NOT NULL CHECK (jsonb_typeof(qualifiers)='object'),
 jurisdiction_ref text NOT NULL CHECK (jurisdiction_ref ~ '^[A-Z]{2}$'),
 UNIQUE(subject_uid,predicate,object_uid,qualifiers,jurisdiction_ref)
);
CREATE TABLE IF NOT EXISTS oih_knowledge.assertion_revisions (
 revision_uid text PRIMARY KEY CHECK (split_part(revision_uid,'-',3)='REV'),
 assertion_uid text NOT NULL REFERENCES oih_knowledge.assertions(assertion_uid),
 id text NOT NULL UNIQUE,
 revision_no integer NOT NULL CHECK (revision_no>0),
 valid_from date, valid_to date,
 end_state text NOT NULL CHECK (end_state IN ('unknown','ongoing','ended')),
 ongoing_checked_on date,
 recorded_at timestamptz NOT NULL,
 status text NOT NULL CHECK (status IN ('candidate','confirmed','conflicting','retracted')),
 UNIQUE(assertion_uid,revision_no),
 CHECK (valid_from IS NULL OR valid_to IS NULL OR valid_from<valid_to)
);
CREATE TABLE IF NOT EXISTS oih_knowledge.revision_evidence (
 revision_uid text NOT NULL REFERENCES oih_knowledge.assertion_revisions(revision_uid),
 ordinal integer NOT NULL CHECK (ordinal>0),
 source_uid text NOT NULL REFERENCES oih_knowledge.sources(source_uid),
 captured_at timestamptz NOT NULL,
 provenance_tier text NOT NULL CHECK (provenance_tier IN ('verified','reported','inferred')),
 PRIMARY KEY(revision_uid,ordinal)
);
CREATE INDEX IF NOT EXISTS knowledge_assertion_object ON oih_knowledge.assertions(object_uid,predicate,jurisdiction_ref);
CREATE INDEX IF NOT EXISTS knowledge_assertion_subject ON oih_knowledge.assertions(subject_uid,predicate);
CREATE INDEX IF NOT EXISTS knowledge_revision_known ON oih_knowledge.assertion_revisions(assertion_uid,recorded_at DESC);
CREATE INDEX IF NOT EXISTS knowledge_evidence_source ON oih_knowledge.revision_evidence(source_uid);
CREATE OR REPLACE FUNCTION oih_knowledge.assertions_as_of(p_known_at timestamptz,p_valid_on date DEFAULT NULL)
RETURNS TABLE(assertion_uid text,revision_uid text,subject_uid text,subject_label text,predicate text,
 object_uid text,object_label text,jurisdiction_ref text,qualifiers jsonb,status text,temporal_status text,
 valid_from date,valid_to date,recorded_at timestamptz,evidence jsonb)
LANGUAGE sql STABLE SECURITY INVOKER SET search_path=pg_catalog AS $fn$
 WITH latest AS (
  SELECT DISTINCT ON (r.assertion_uid) r.* FROM oih_knowledge.assertion_revisions r
  WHERE r.recorded_at<=p_known_at ORDER BY r.assertion_uid,r.revision_no DESC
 )
 SELECT a.assertion_uid,r.revision_uid,a.subject_uid,s.label,a.predicate,a.object_uid,o.label,
 a.jurisdiction_ref,a.qualifiers,r.status,
 CASE WHEN p_valid_on IS NULL THEN 'not_requested'
      WHEN r.valid_from IS NOT NULL AND (r.valid_to IS NOT NULL OR
        (r.end_state='ongoing' AND p_valid_on<=r.ongoing_checked_on)) THEN 'supported'
      ELSE 'uncertain' END,
 r.valid_from,r.valid_to,r.recorded_at,
 (SELECT jsonb_agg(to_jsonb(src)||jsonb_build_object('captured_at',ev.captured_at,'provenance_tier',ev.provenance_tier) ORDER BY ev.ordinal)
  FROM oih_knowledge.revision_evidence ev JOIN oih_knowledge.sources src USING(source_uid)
  WHERE ev.revision_uid=r.revision_uid)
 FROM oih_knowledge.assertions a JOIN latest r USING(assertion_uid)
 JOIN oih_knowledge.objects s ON s.uid=a.subject_uid JOIN oih_knowledge.objects o ON o.uid=a.object_uid
 WHERE r.status<>'retracted' AND (p_valid_on IS NULL OR
  ((r.valid_from IS NULL OR r.valid_from<=p_valid_on) AND (r.valid_to IS NULL OR p_valid_on<r.valid_to)))
 ORDER BY a.assertion_uid
$fn$;

CREATE OR REPLACE FUNCTION oih_knowledge.officeholders_as_of(p_post_uid text,p_valid_on date,p_known_at timestamptz)
RETURNS TABLE(person_uid text,person_name text,post_uid text,post_name text,
 organization_or_unit_uid text,assignment_uid text,revision_uid text,valid_from date,valid_to date,
 recorded_at timestamptz,temporal_status text,source_url text)
LANGUAGE sql STABLE SECURITY INVOKER SET search_path=pg_catalog AS $fn$
 WITH matches AS (
  SELECT r.*, p.label AS person_label, post.label AS post_label, n.parent_uid, src.url
  FROM oih_context.roles_as_of(NULL::text,p_valid_on,p_known_at,NULL::text) r
  JOIN oih_context.role_definitions d ON d.role_uid=r.role_uid
  JOIN oih_knowledge.objects p ON p.uid=r.subject_uid
  JOIN oih_knowledge.objects post ON post.uid=r.scope_uid
  JOIN oih_context.nodes n ON n.uid=r.scope_uid
  JOIN oih_knowledge.sources src ON src.source_uid=r.evidence_ref
  WHERE d.role_code='RLD-PUBLIC-OFFICEHOLDER' AND r.scope_uid=p_post_uid
 )
 SELECT m.subject_uid,m.person_label,m.scope_uid,m.post_label,m.parent_uid,
 m.assignment_uid,m.revision_uid,m.valid_from,m.valid_to,m.recorded_at,
 CASE WHEN m.valid_to IS NULL OR m.valid_from=p_valid_on OR count(*) OVER()>1
      THEN 'uncertain' ELSE 'supported' END,m.url
 FROM matches m ORDER BY m.assignment_uid
$fn$;
-- The projection uses the existing private schema access pattern; no grants.
REVOKE ALL ON ALL TABLES IN SCHEMA oih_knowledge FROM PUBLIC;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA oih_knowledge FROM PUBLIC;
COMMIT;
