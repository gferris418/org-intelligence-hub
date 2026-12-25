\set ON_ERROR_STOP on
-- CI-only rehearsal. Never execute this file on a live database.
BEGIN;
DO $guard$
BEGIN
 IF current_database() <> 'oih_context_rehearsal' OR current_user <> 'postgres' THEN
  RAISE EXCEPTION 'requires dedicated disposable rehearsal database';
 END IF;
 IF EXISTS (SELECT 1 FROM public.own_companies)
 OR EXISTS (SELECT 1 FROM oih_context.nodes) THEN
  RAISE EXCEPTION 'rehearsal database must be empty';
 END IF;
END $guard$;
CREATE TEMP TABLE contextual_plan (payload jsonb NOT NULL);
INSERT INTO contextual_plan VALUES (:'plan'::jsonb);
DO $load$
DECLARE
 p jsonb := (SELECT payload FROM contextual_plan);
 row_json jsonb;
 table_name text;
 mismatch boolean;
 expected_count integer;
 actual_count integer;
BEGIN
 IF p->>'status' <> 'review_required' OR p->>'writes_performed' <> 'false' THEN
  RAISE EXCEPTION 'unexpected source plan status';
 END IF;
 -- Only fixture placeholders for the pre-existing company foreign keys.
 INSERT INTO public.own_companies(id,name)
 SELECT native_id,'Disposable company fixture' FROM
 jsonb_to_recordset(p->'records'->'company_scopes') AS x(native_id text);

 -- Typed imports in the planner's dependency order. No dynamic payload SQL.
 FOR row_json IN SELECT value FROM jsonb_array_elements(p->'records'->'nodes')
 WITH ORDINALITY AS x(value,ord) ORDER BY ord LOOP
  INSERT INTO oih_context.nodes(uid,kind,name,source_ref,parent_uid,function_uid,
    definition_uid,accountable_party_uid,context_kind)
  SELECT uid,kind,name,source_ref,parent_uid,function_uid,definition_uid,
    accountable_party_uid,context_kind
  FROM jsonb_populate_record(NULL::oih_context.nodes,row_json);
 END LOOP;
 INSERT INTO oih_context.aliases
 SELECT * FROM jsonb_populate_recordset(NULL::oih_context.aliases,p->'records'->'aliases');
 INSERT INTO oih_context.company_scopes
 SELECT * FROM jsonb_populate_recordset(NULL::oih_context.company_scopes,p->'records'->'company_scopes');
 INSERT INTO oih_context.role_definitions
 SELECT * FROM jsonb_populate_recordset(NULL::oih_context.role_definitions,p->'records'->'role_definitions');
 INSERT INTO oih_context.role_assignments
 SELECT * FROM jsonb_populate_recordset(NULL::oih_context.role_assignments,p->'records'->'role_assignments');
 FOR row_json IN SELECT value FROM jsonb_array_elements(p->'records'->'role_revisions')
 WITH ORDINALITY AS x(value,ord) ORDER BY ord LOOP
  INSERT INTO oih_context.role_revisions
  SELECT * FROM jsonb_populate_record(NULL::oih_context.role_revisions,row_json);
 END LOOP;

 -- Compare exact typed row sets both directions (not just counts).
 FOREACH table_name IN ARRAY ARRAY['nodes','aliases','company_scopes','role_definitions','role_assignments','role_revisions'] LOOP
  expected_count := jsonb_array_length(p->'records'->table_name);
  EXECUTE format('SELECT count(*) FROM oih_context.%I',table_name) INTO actual_count;
  IF actual_count <> expected_count OR actual_count <> (p->'counts'->>table_name)::integer THEN
   RAISE EXCEPTION 'count mismatch for %',table_name;
  END IF;
  EXECUTE format($query$
    WITH expected AS (
      SELECT jsonb_strip_nulls(to_jsonb(x) - 'serial') AS row
      FROM jsonb_populate_recordset(NULL::oih_context.%I,$1) AS x
    ), actual AS (
      SELECT jsonb_strip_nulls(to_jsonb(x) - 'serial') AS row
      FROM oih_context.%I AS x
    )
    SELECT EXISTS ((SELECT row FROM expected EXCEPT ALL SELECT row FROM actual)
                   UNION ALL (SELECT row FROM actual EXCEPT ALL SELECT row FROM expected))
  $query$,table_name,table_name) INTO mismatch USING p->'records'->table_name;
  IF mismatch THEN RAISE EXCEPTION 'typed row parity failed for %',table_name; END IF;
  RAISE NOTICE 'Verified table %: % rows',table_name,actual_count;
 END LOOP;
 IF (SELECT count(*) FROM oih_context.legacy_organization_refs) <>
     (SELECT count(*) FROM oih_context.aliases a JOIN oih_context.nodes n ON n.uid=a.node_uid
      WHERE n.kind='organization' AND a.alias ~ '^(OWN|ENT-BUY|ENT-SUP)-') THEN
  RAISE EXCEPTION 'legacy reference projection mismatch';
 END IF;
END $load$;

-- Load the second, independently validated plan into the disposable projection.
CREATE TEMP TABLE knowledge_plan (payload jsonb NOT NULL);
INSERT INTO knowledge_plan VALUES (:'knowledge'::jsonb);
DO $knowledge$
DECLARE
 p jsonb := (SELECT payload FROM knowledge_plan);
 table_name text;
 mismatch boolean;
 expected_count integer;
 actual_count integer;
 post_uid text;
BEGIN
 IF p->>'status' <> 'review_required' OR p->>'writes_performed' <> 'false'
 OR p->>'context_plan_sha256' IS DISTINCT FROM (SELECT payload->>'plan_sha256' FROM contextual_plan) THEN
  RAISE EXCEPTION 'knowledge plan is not bound to contextual plan';
 END IF;
 FOREACH table_name IN ARRAY ARRAY['sources','objects','reference_codes','assertions','assertion_revisions','revision_evidence'] LOOP
  IF NOT (p->'records' ? table_name) THEN
   RAISE EXCEPTION 'missing projection table %',table_name;
  END IF;
  EXECUTE format('INSERT INTO oih_knowledge.%I SELECT * FROM jsonb_populate_recordset(NULL::oih_knowledge.%I,$1)',table_name,table_name)
   USING p->'records'->table_name;
  expected_count := jsonb_array_length(p->'records'->table_name);
  EXECUTE format('SELECT count(*) FROM oih_knowledge.%I',table_name) INTO actual_count;
  IF actual_count <> expected_count OR actual_count <> (p->'counts'->>table_name)::integer THEN
   RAISE EXCEPTION 'knowledge count mismatch for %',table_name;
  END IF;
  EXECUTE format($query$
    WITH expected AS (
      SELECT to_jsonb(x) AS row FROM jsonb_populate_recordset(NULL::oih_knowledge.%I,$1) AS x
    ), actual AS (
      SELECT to_jsonb(x) AS row FROM oih_knowledge.%I AS x
    )
    SELECT EXISTS ((SELECT row FROM expected EXCEPT ALL SELECT row FROM actual)
                   UNION ALL (SELECT row FROM actual EXCEPT ALL SELECT row FROM expected))
  $query$,table_name,table_name) INTO mismatch USING p->'records'->table_name;
  IF mismatch THEN RAISE EXCEPTION 'knowledge typed parity failed for %',table_name; END IF;
  RAISE NOTICE 'Verified knowledge table %: % rows',table_name,actual_count;
 END LOOP;
 IF NOT EXISTS (SELECT 1 FROM oih_knowledge.reference_codes
    WHERE standard_code='ISIC_REV5' AND code='14' AND label='Manufacture of wearing apparel')
 OR NOT EXISTS (SELECT 1 FROM oih_knowledge.reference_codes
    WHERE standard_code='COFOG_1999' AND code='04.5.2') THEN
  RAISE EXCEPTION 'edition-specific reference lookup failed';
 END IF;
 IF (SELECT count(*) FROM oih_knowledge.assertions_as_of('2026-12-26T00:00:00Z', '2026-12-25')
   WHERE predicate='government_mandate' AND jurisdiction_ref='BD' AND
   object_uid='OIH-0000000989-TAX-GLB-TAXONOMY-SECTORS-MARITIME' AND temporal_status='uncertain'
   AND subject_label IS NOT NULL AND jsonb_array_length(evidence)>0) < 3 THEN
  RAISE EXCEPTION 'maritime mandate retrieval failed';
 END IF;
 IF (SELECT count(*) FROM oih_knowledge.assertions_as_of('2026-12-26T00:00:00Z', '2026-12-25')
   WHERE predicate='government_mandate' AND jurisdiction_ref='BD' AND
   object_uid='OIH-0000000988-TAX-GLB-TAXONOMY-INDUSTRIES-GARMENT-MANUFACTURING'
   AND subject_label IS NOT NULL AND jsonb_array_length(evidence)>0) < 2 THEN
  RAISE EXCEPTION 'garments mandate retrieval failed';
 END IF;
 IF EXISTS (SELECT 1 FROM oih_knowledge.assertions_as_of('2020-01-01T00:00:00Z',NULL)) THEN
  RAISE EXCEPTION 'knowledge-time filtering failed';
 END IF;
 SELECT node_uid INTO post_uid FROM oih_context.aliases WHERE alias='POST-BD-MHA-MINISTER';
 IF post_uid IS NULL OR (SELECT count(*) FROM oih_knowledge.officeholders_as_of(post_uid,'2021-06-01','2026-12-26T00:00:00Z')
   WHERE person_name='Asaduzzaman Khan' AND source_url LIKE 'https://moha.gov.bd/%'
   AND temporal_status='supported') <> 1 THEN
  RAISE EXCEPTION 'historical officeholder retrieval failed';
 END IF;
 IF EXISTS (SELECT 1 FROM oih_knowledge.officeholders_as_of(post_uid,'2021-06-01','2020-01-01T00:00:00Z')) THEN
  RAISE EXCEPTION 'historical officeholder knowledge-time filtering failed';
 END IF;
END $knowledge$;

ROLLBACK;
DO $verify$
BEGIN
 IF EXISTS (SELECT 1 FROM public.own_companies)
 OR EXISTS (SELECT 1 FROM oih_context.nodes)
 OR EXISTS (SELECT 1 FROM oih_context.role_revisions)
 OR EXISTS (SELECT 1 FROM oih_knowledge.objects)
 OR EXISTS (SELECT 1 FROM oih_knowledge.sources)
 OR EXISTS (SELECT 1 FROM oih_knowledge.assertion_revisions) THEN
  RAISE EXCEPTION 'rehearsal rollback failed';
 END IF;
END $verify$;
\echo Contextual candidate row parity and rollback verified.

-- Rehearse the actual append-only importer independently of the reference loader.
BEGIN;
CREATE TEMP TABLE refresh_context_plan(payload jsonb NOT NULL);
CREATE TEMP TABLE refresh_knowledge_plan(payload jsonb NOT NULL);
INSERT INTO refresh_context_plan VALUES (:'plan'::jsonb);
INSERT INTO refresh_knowledge_plan VALUES (:'knowledge'::jsonb);
-- The disposable database supplies only the already-required company keys.
INSERT INTO public.own_companies(id,name)
SELECT native_id,'Disposable company fixture' FROM
jsonb_to_recordset((SELECT payload->'records'->'company_scopes' FROM refresh_context_plan)) AS x(native_id text);
DO $refresh$
DECLARE
 c jsonb := (SELECT payload FROM refresh_context_plan);
 k jsonb := (SELECT payload FROM refresh_knowledge_plan);
 result jsonb;
 next_plan jsonb;
 conflicting jsonb;
 expected integer;
BEGIN
 SELECT sum(value::integer) INTO expected FROM jsonb_each_text(k->'counts');
 result := oih_knowledge.materialize_snapshot(c,k);
 IF (result->'inserted'->>'knowledge.sources')::integer <> (k->'counts'->>'sources')::integer
 OR (result->'inserted'->>'context.nodes')::integer <> (c->'counts'->>'nodes')::integer THEN
  RAISE EXCEPTION 'initial import count mismatch';
 END IF;
 result := oih_knowledge.materialize_snapshot(c,k);
 IF EXISTS(SELECT 1 FROM jsonb_each_text(result->'inserted') WHERE value::integer<>0) THEN
  RAISE EXCEPTION 'identical replay inserted duplicates';
 END IF;
 -- Add one independent synthetic source without touching existing identities.
 next_plan := jsonb_set(k,'{records,sources}',(k->'records'->'sources') ||
  jsonb_build_array(jsonb_build_object(
    'source_uid','OIH-9899999998-EVD-GLB-REFRESH-FIXTURE','id','SRC-REFRESH-FIXTURE',
    'url','https://example.org/refresh-fixture','title','Disposable fixture',
    'publisher','Fixture','source_date',NULL,'date_kind','unknown')));
 next_plan := jsonb_set(next_plan,'{counts,sources}',to_jsonb((k->'counts'->>'sources')::integer+1));
 result := oih_knowledge.materialize_snapshot(c,next_plan);
 IF (result->'inserted'->>'knowledge.sources')::integer <> 1 OR
 EXISTS(SELECT 1 FROM jsonb_each_text(result->'inserted') WHERE key<>'knowledge.sources' AND value::integer<>0) THEN
  RAISE EXCEPTION 'incremental import did not isolate the added source';
 END IF;
 BEGIN
  PERFORM oih_knowledge.materialize_snapshot(c,k);
  RAISE EXCEPTION 'stale plan was accepted';
 EXCEPTION WHEN check_violation THEN NULL;
 END;
 conflicting := jsonb_set(next_plan,'{records,sources,0,title}','"Changed without revision"'::jsonb);
 BEGIN
  PERFORM oih_knowledge.materialize_snapshot(c,conflicting);
  RAISE EXCEPTION 'conflicting plan was accepted';
 EXCEPTION WHEN check_violation THEN NULL;
 END;
 IF (SELECT count(*) FROM oih_knowledge.sources) <> (next_plan->'counts'->>'sources')::integer THEN
  RAISE EXCEPTION 'failed imports changed stored rows';
 END IF;
 result := oih_knowledge.materialize_snapshot(c,next_plan);
 IF EXISTS(SELECT 1 FROM jsonb_each_text(result->'inserted') WHERE value::integer<>0) THEN
  RAISE EXCEPTION 'post-conflict replay mismatch';
 END IF;
 RAISE NOTICE 'Initial, repeat, append, stale and conflicting import checks passed';
END $refresh$;
ROLLBACK;
DO $refresh_verify$
BEGIN
 IF EXISTS (SELECT 1 FROM oih_context.nodes) OR EXISTS (SELECT 1 FROM oih_knowledge.sources)
 OR EXISTS (SELECT 1 FROM public.own_companies) THEN
  RAISE EXCEPTION 'incremental rehearsal rollback failed';
 END IF;
END $refresh_verify$;
