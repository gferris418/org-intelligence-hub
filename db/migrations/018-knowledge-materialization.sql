-- PHA-89: append-only, transactional import of a reviewed Git snapshot.
-- Apply after 016 and 017. No production cutover or scheduled sync implied.
BEGIN;
CREATE OR REPLACE FUNCTION oih_knowledge.materialize_snapshot(p_context jsonb,p_knowledge jsonb)
RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog AS $fn$
DECLARE
 item record;
 payload jsonb;
 rows_json jsonb;
 row_json jsonb;
 qualified text;
 cols text;
 selected_cols text;
 matches text;
 mismatch boolean;
 expected_count integer;
 before_count integer;
 after_count integer;
 inserted jsonb := '{}'::jsonb;
 totals jsonb := '{}'::jsonb;
BEGIN
 IF p_context->>'status' IS DISTINCT FROM 'review_required'
 OR p_knowledge->>'status' IS DISTINCT FROM 'review_required'
 OR p_context->>'writes_performed' IS DISTINCT FROM 'false'
 OR p_knowledge->>'writes_performed' IS DISTINCT FROM 'false'
 OR p_context->>'plan_sha256' IS NULL
 OR p_knowledge->>'context_plan_sha256' IS DISTINCT FROM p_context->>'plan_sha256'
 OR p_knowledge->>'plan_sha256' IS NULL THEN
  RAISE EXCEPTION 'incompatible snapshot envelopes' USING ERRCODE='23514';
 END IF;
 -- Serialize imports; table locks also exclude concurrent direct writers.
 LOCK TABLE oih_context.nodes,oih_context.aliases,oih_context.company_scopes,
 oih_context.role_definitions,oih_context.role_assignments,oih_context.role_revisions,
 oih_knowledge.sources,oih_knowledge.objects,oih_knowledge.reference_codes,
 oih_knowledge.assertions,oih_knowledge.assertion_revisions,oih_knowledge.revision_evidence
 IN SHARE ROW EXCLUSIVE MODE;
 FOR item IN SELECT * FROM (VALUES
 (1,'context','oih_context','nodes',ARRAY['uid'],true),
 (2,'context','oih_context','aliases',ARRAY['alias'],false),
 (3,'context','oih_context','company_scopes',ARRAY['company_uid'],false),
 (4,'context','oih_context','role_definitions',ARRAY['role_uid'],false),
 (5,'context','oih_context','role_assignments',ARRAY['assignment_uid'],false),
 (6,'context','oih_context','role_revisions',ARRAY['revision_uid'],true),
 (7,'knowledge','oih_knowledge','sources',ARRAY['source_uid'],false),
 (8,'knowledge','oih_knowledge','objects',ARRAY['uid'],false),
 (9,'knowledge','oih_knowledge','reference_codes',ARRAY['code_uid'],false),
 (10,'knowledge','oih_knowledge','assertions',ARRAY['assertion_uid'],false),
 (11,'knowledge','oih_knowledge','assertion_revisions',ARRAY['revision_uid'],false),
 (12,'knowledge','oih_knowledge','revision_evidence',ARRAY['revision_uid','ordinal'],false)
 ) AS t(ord,group_name,schema_name,table_name,key_cols,ordered) ORDER BY ord
 LOOP
  payload := CASE WHEN item.group_name='context' THEN p_context ELSE p_knowledge END;
  rows_json := payload->'records'->item.table_name;
  IF jsonb_typeof(rows_json) IS DISTINCT FROM 'array' THEN
   RAISE EXCEPTION 'missing snapshot table %',item.table_name USING ERRCODE='23514';
  END IF;
  expected_count := jsonb_array_length(rows_json);
  IF (payload->'counts'->>item.table_name)::integer IS DISTINCT FROM expected_count THEN
   RAISE EXCEPTION 'snapshot count mismatch for %',item.table_name USING ERRCODE='23514';
  END IF;
  qualified := format('%I.%I',item.schema_name,item.table_name);
  SELECT string_agg(format('%I',a.attname),',' ORDER BY a.attnum),
         string_agg(format('x.%I',a.attname),',' ORDER BY a.attnum)
  INTO cols,selected_cols FROM pg_attribute a
  WHERE a.attrelid=qualified::regclass AND a.attnum>0 AND NOT a.attisdropped AND a.attgenerated='';
  SELECT string_agg(format('t.%I=x.%I',k,k),' AND ') INTO matches FROM unnest(item.key_cols) k;
  -- Compare typed existing rows with expected rows before inserting. No
  -- overwrite, deletion, or implicit retirement of historical data.
  EXECUTE format($q$
   WITH expected AS (SELECT to_jsonb(x)-'serial' AS row FROM jsonb_populate_recordset(NULL::%s,$1) x),
        actual AS (SELECT to_jsonb(x)-'serial' AS row FROM %s x)
   SELECT EXISTS(SELECT row FROM actual EXCEPT ALL SELECT row FROM expected)
  $q$,qualified,qualified) INTO mismatch USING rows_json;
  IF mismatch THEN
   RAISE EXCEPTION 'existing row differs or is missing from snapshot: %',qualified USING ERRCODE='23514';
  END IF;
  EXECUTE format('SELECT count(*) FROM %s',qualified) INTO before_count;
  IF item.ordered THEN
   -- Nodes are topologically ordered; contextual revisions have an append trigger.
   FOR row_json IN SELECT value FROM jsonb_array_elements(rows_json) WITH ORDINALITY AS v(value,ord) ORDER BY ord LOOP
    EXECUTE format('INSERT INTO %s(%s) SELECT %s FROM jsonb_populate_record(NULL::%s,$1) x WHERE NOT EXISTS (SELECT 1 FROM %s t WHERE %s)',
     qualified,cols,selected_cols,qualified,qualified,matches) USING row_json;
   END LOOP;
  ELSE
   EXECUTE format('INSERT INTO %s(%s) SELECT %s FROM jsonb_populate_recordset(NULL::%s,$1) x WHERE NOT EXISTS (SELECT 1 FROM %s t WHERE %s)',
    qualified,cols,selected_cols,qualified,qualified,matches) USING rows_json;
  END IF;
  EXECUTE format('SELECT count(*) FROM %s',qualified) INTO after_count;
  EXECUTE format($q$
   WITH expected AS (SELECT to_jsonb(x)-'serial' AS row FROM jsonb_populate_recordset(NULL::%s,$1) x),
        actual AS (SELECT to_jsonb(x)-'serial' AS row FROM %s x)
   SELECT EXISTS((SELECT row FROM actual EXCEPT ALL SELECT row FROM expected)
     UNION ALL (SELECT row FROM expected EXCEPT ALL SELECT row FROM actual))
  $q$,qualified,qualified) INTO mismatch USING rows_json;
  IF mismatch OR after_count<>expected_count THEN
   RAISE EXCEPTION 'snapshot row parity failed: %',qualified USING ERRCODE='23514';
  END IF;
  inserted := inserted||jsonb_build_object(item.group_name||'.'||item.table_name,after_count-before_count);
  totals := totals||jsonb_build_object(item.group_name||'.'||item.table_name,after_count);
 END LOOP;
 RETURN jsonb_build_object('status','materialized','inserted',inserted,'counts',totals,
  'context_plan_sha256',p_context->>'plan_sha256','knowledge_plan_sha256',p_knowledge->>'plan_sha256');
END $fn$;
REVOKE ALL ON FUNCTION oih_knowledge.materialize_snapshot(jsonb,jsonb) FROM PUBLIC;
COMMIT;
