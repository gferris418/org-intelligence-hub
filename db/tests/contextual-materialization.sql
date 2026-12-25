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
ROLLBACK;
DO $verify$
BEGIN
 IF EXISTS (SELECT 1 FROM public.own_companies)
 OR EXISTS (SELECT 1 FROM oih_context.nodes)
 OR EXISTS (SELECT 1 FROM oih_context.role_revisions) THEN
  RAISE EXCEPTION 'rehearsal rollback failed';
 END IF;
END $verify$;
\echo Contextual candidate row parity and rollback verified.
