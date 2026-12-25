\set ON_ERROR_STOP on
BEGIN;
CREATE ROLE oih_test_a NOLOGIN;
CREATE ROLE oih_test_b NOLOGIN;
CREATE ROLE oih_test_unmapped NOLOGIN;
CREATE ROLE oih_test_owner NOLOGIN;
INSERT INTO own_companies(id,name) VALUES ('OWN-BD-TEST-A','Test A'),('OWN-BD-TEST-B','Test B');
INSERT INTO oih_security.login_scope(login_name,company_id) VALUES ('oih_test_a','OWN-BD-TEST-A'),('oih_test_b','OWN-BD-TEST-B');
INSERT INTO oih_security.owner_logins(login_name) VALUES ('oih_test_owner');
INSERT INTO opportunities(id,title,own_company_id) VALUES ('OPP-9999-001','A','OWN-BD-TEST-A'),('OPP-9999-002','B','OWN-BD-TEST-B'),('OPP-9999-003','Unscoped',NULL);
INSERT INTO entity_edges(from_id,relation,to_id,own_company_id) VALUES ('A','test','X','OWN-BD-TEST-A'),('B','test','X','OWN-BD-TEST-B'),('U','test','X',NULL);
INSERT INTO telemetry_runs(run_id,worker,started_at,status,own_company_id) VALUES ('A','test',now(),'success','OWN-BD-TEST-A'),('B','test',now(),'success','OWN-BD-TEST-B'),('U','test',now(),'success',NULL);
GRANT SELECT ON entity_edges,telemetry_runs,own_companies TO oih_test_a,oih_test_b,oih_test_unmapped,oih_test_owner;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.opportunities TO oih_test_a,oih_test_b,oih_test_unmapped,oih_test_owner;
SET SESSION AUTHORIZATION oih_test_owner;
DO $test$
BEGIN
 IF (SELECT array_agg(id ORDER BY id) FROM own_companies) IS DISTINCT FROM ARRAY['OWN-BD-TEST-A','OWN-BD-TEST-B'] THEN RAISE EXCEPTION 'Owner cannot see both companies'; END IF;
 IF (SELECT array_agg(id ORDER BY id) FROM opportunities) IS DISTINCT FROM ARRAY['OPP-9999-001','OPP-9999-002','OPP-9999-003'] THEN RAISE EXCEPTION 'Owner consolidated visibility failed'; END IF;
 IF (SELECT array_agg(from_id ORDER BY from_id) FROM entity_edges) IS DISTINCT FROM ARRAY['A','B','U'] THEN RAISE EXCEPTION 'Owner consolidated edge visibility failed'; END IF;
 IF (SELECT array_agg(run_id ORDER BY run_id) FROM telemetry_runs) IS DISTINCT FROM ARRAY['A','B','U'] THEN RAISE EXCEPTION 'Owner consolidated telemetry visibility failed'; END IF;
END $test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION oih_test_a;
SELECT set_config('app.own_company_id','__ADMIN__',true);
DO $test$
BEGIN
 IF (SELECT array_agg(from_id ORDER BY from_id) FROM entity_edges) IS DISTINCT FROM ARRAY['A'] OR (SELECT array_agg(run_id ORDER BY run_id) FROM telemetry_runs) IS DISTINCT FROM ARRAY['A'] OR (SELECT array_agg(id ORDER BY id) FROM own_companies) IS DISTINCT FROM ARRAY['OWN-BD-TEST-A'] THEN RAISE EXCEPTION 'Additional tenant tables leak'; END IF;
 IF (SELECT array_agg(id ORDER BY id) FROM opportunities) IS DISTINCT FROM ARRAY['OPP-9999-001'] THEN RAISE EXCEPTION 'A visibility failure'; END IF;
 UPDATE opportunities SET title='blocked' WHERE id='OPP-9999-002';
 IF FOUND THEN RAISE EXCEPTION 'Cross-tenant update'; END IF;
 DELETE FROM opportunities WHERE id='OPP-9999-002';
 IF FOUND THEN RAISE EXCEPTION 'Cross-tenant delete'; END IF;
 BEGIN
  INSERT INTO opportunities(id,title,own_company_id) VALUES ('OPP-9999-004','blocked','OWN-BD-TEST-B');
  RAISE EXCEPTION 'Cross-tenant insert';
 EXCEPTION WHEN insufficient_privilege THEN NULL;
 END;
 BEGIN
  UPDATE opportunities SET own_company_id='OWN-BD-TEST-B' WHERE id='OPP-9999-001';
  RAISE EXCEPTION 'Tenant reassignment';
 EXCEPTION WHEN insufficient_privilege THEN NULL;
 END;
 INSERT INTO opportunities(id,title,own_company_id) VALUES ('OPP-9999-005','allowed','OWN-BD-TEST-A');
 UPDATE opportunities SET title='updated' WHERE id='OPP-9999-005';
 IF NOT FOUND THEN RAISE EXCEPTION 'Own update denied'; END IF;
 DELETE FROM opportunities WHERE id='OPP-9999-005';
 IF NOT FOUND THEN RAISE EXCEPTION 'Own delete denied'; END IF;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION oih_test_b;
SELECT set_config('app.own_company_id','OWN-BD-TEST-A',true);
DO $test$
BEGIN
 IF (SELECT array_agg(from_id ORDER BY from_id) FROM entity_edges) IS DISTINCT FROM ARRAY['B'] OR (SELECT array_agg(run_id ORDER BY run_id) FROM telemetry_runs) IS DISTINCT FROM ARRAY['B'] OR (SELECT array_agg(id ORDER BY id) FROM own_companies) IS DISTINCT FROM ARRAY['OWN-BD-TEST-B'] THEN RAISE EXCEPTION 'B additional tenant tables leak'; END IF;
 IF (SELECT array_agg(id ORDER BY id) FROM opportunities) IS DISTINCT FROM ARRAY['OPP-9999-002'] THEN RAISE EXCEPTION 'B visibility failure'; END IF;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION oih_test_unmapped;
SELECT set_config('app.own_company_id','__ADMIN__',true);
DO $test$
BEGIN
 IF oih_security.company_id() IS NOT NULL OR EXISTS (SELECT 1 FROM opportunities) OR EXISTS (SELECT 1 FROM entity_edges) OR EXISTS (SELECT 1 FROM telemetry_runs) OR EXISTS (SELECT 1 FROM own_companies) THEN RAISE EXCEPTION 'Unmapped login acquired scope'; END IF;
END
$test$;
RESET SESSION AUTHORIZATION;
DO $test$
BEGIN
 INSERT INTO own_companies(id,name,status) VALUES ('OWN-BD-TEST-UNKNOWN','Unknown Status Fixture','unknown');
 IF NOT EXISTS (SELECT 1 FROM own_companies WHERE id='OWN-BD-TEST-UNKNOWN' AND status='unknown') THEN RAISE EXCEPTION 'Unknown company status not supported'; END IF;
END $test$;

-- PHA-52: catalog invariants and remaining tenant/view/shared-table coverage.
DO $test$
BEGIN
 IF (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = 'public' AND c.relkind = 'r' AND c.relrowsecurity AND c.relforcerowsecurity) <> 12 THEN
  RAISE EXCEPTION 'Expected 12 forced-RLS public tables';
 END IF;
 IF (SELECT count(*) FROM pg_policies WHERE schemaname = 'public' AND policyname = 'tenant_isolation') <> 8 THEN
  RAISE EXCEPTION 'Expected 8 tenant_isolation policies';
 END IF;
 IF (SELECT count(*) FROM pg_policies WHERE schemaname = 'public' AND policyname = 'tenant_scope') <> 4 THEN
  RAISE EXCEPTION 'Expected 4 tenant_scope policies';
 END IF;
 IF (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = 'public' AND c.relkind = 'v' AND c.relname LIKE 'v_%' AND 'security_invoker=true' = ANY (c.reloptions)) <> 4 THEN
  RAISE EXCEPTION 'Expected 4 security_invoker views';
 END IF;
 IF EXISTS (
  SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
  WHERE n.nspname = 'public' AND c.relkind = 'r'
    AND c.relname IN ('entities','entity_aliases','people','ref_classification_codes','ref_classification_crosswalks')
    AND (c.relrowsecurity OR c.relforcerowsecurity)
 ) THEN
  RAISE EXCEPTION 'Shared/reference tables unexpectedly have RLS';
 END IF;
END $test$;

INSERT INTO decisions(id,decision_type,target_type,target_id,decision,own_company_id) VALUES
 ('DEC-9999-001','other','opportunity','OPP-9999-001','A','OWN-BD-TEST-A'),
 ('DEC-9999-002','other','opportunity','OPP-9999-002','B','OWN-BD-TEST-B'),
 ('DEC-9999-003','other','opportunity','OPP-9999-003','Unscoped',NULL);
INSERT INTO projects(id,title,own_company_id) VALUES
 ('PRJ-9999-001','A','OWN-BD-TEST-A'),
 ('PRJ-9999-002','B','OWN-BD-TEST-B'),
 ('PRJ-9999-003','Unscoped',NULL);
INSERT INTO intelligence_notes(id,title,provenance_tier,own_company_ids) VALUES
 ('NOTE-A','A','reported',ARRAY['OWN-BD-TEST-A']),
 ('NOTE-B','B','reported',ARRAY['OWN-BD-TEST-B']),
 ('NOTE-U','Unscoped','reported','{}'),
 ('NOTE-M','Mixed','reported',ARRAY['OWN-BD-TEST-A','OWN-BD-TEST-B']);
INSERT INTO temporal_events(event_id,scale_level,event_type,valid_from,own_company_id) VALUES
 ('TEV-9999-0001','micro','test',now() - interval '1 hour','OWN-BD-TEST-A'),
 ('TEV-9999-0002','micro','test',now() - interval '1 hour','OWN-BD-TEST-B'),
 ('TEV-9999-0003','micro','test',now() - interval '1 hour',NULL);
INSERT INTO indicators(obs_id,indicator_id,scale_level,value_text,own_company_id) VALUES
 ('OBS-9999-0001','IND-A','micro','A','OWN-BD-TEST-A'),
 ('OBS-9999-0002','IND-B','micro','B','OWN-BD-TEST-B'),
 ('OBS-9999-0003','IND-U','micro','U',NULL);
INSERT INTO forecasts(forecast_id,subject_type,subject_id,scale_level,prediction_type,horizon_days,predicted_probability,confidence_level,model_version,own_company_id) VALUES
 ('FCST-9999-0001','custom','A','micro','probability',7,0.4,0.8,'test','OWN-BD-TEST-A'),
 ('FCST-9999-0002','custom','B','micro','probability',7,0.4,0.8,'test','OWN-BD-TEST-B'),
 ('FCST-9999-0003','custom','U','micro','probability',7,0.4,0.8,'test',NULL);
INSERT INTO opportunity_awards(award_id,opportunity_id,own_company_id,renewal_window_date,contract_end_date) VALUES
 ('AWD-9999-0001','OPP-9999-001','OWN-BD-TEST-A',current_date + 7,current_date + 30),
 ('AWD-9999-0002','OPP-9999-002','OWN-BD-TEST-B',current_date + 7,current_date + 30),
 ('AWD-9999-0003','OPP-9999-003',NULL,current_date + 7,current_date + 30);
INSERT INTO party_roles(id,party_type,party_id,target_org_id,role_type,valid_from,own_company_id) VALUES
 ('ROLE-9999-001','organization','OWN-BD-TEST-A','OWN-BD-TEST-A','operator',current_date,'OWN-BD-TEST-A'),
 ('ROLE-9999-002','organization','OWN-BD-TEST-B','OWN-BD-TEST-B','operator',current_date,'OWN-BD-TEST-B'),
 ('ROLE-9999-003','organization','OWN-BD-TEST-A','OWN-BD-TEST-A','observer',current_date,NULL);
INSERT INTO entities(id,entity_type,name) VALUES ('ENT-BUY-BD-TEST','buyer','Shared Buyer Fixture');
INSERT INTO entity_aliases(entity_id,alias) VALUES ('ENT-BUY-BD-TEST','Shared Alias Fixture');
INSERT INTO people(id,display_name) VALUES ('PER-BD-TEST','Shared Person Fixture');
INSERT INTO ref_classification_codes(standard_code,code,level_rank,level_name,title,edition) VALUES
 ('TEST_STD','A',1,'section','Shared classification fixture','test');

GRANT SELECT ON decisions,projects,intelligence_notes,temporal_events,indicators,forecasts,opportunity_awards,party_roles,entities,entity_aliases,people,ref_classification_codes,ref_classification_crosswalks,v_current_temporal_events,v_latest_indicators,v_open_forecasts,v_upcoming_renewals TO oih_test_a,oih_test_b,oih_test_unmapped,oih_test_owner;

SET SESSION AUTHORIZATION oih_test_owner;
DO $test$
BEGIN
 IF (SELECT array_agg(id ORDER BY id) FROM decisions) IS DISTINCT FROM ARRAY['DEC-9999-001','DEC-9999-002','DEC-9999-003'] THEN RAISE EXCEPTION 'Owner decision visibility failed'; END IF;
 IF (SELECT array_agg(id ORDER BY id) FROM projects) IS DISTINCT FROM ARRAY['PRJ-9999-001','PRJ-9999-002','PRJ-9999-003'] THEN RAISE EXCEPTION 'Owner project visibility failed'; END IF;
 IF (SELECT array_agg(id ORDER BY id) FROM intelligence_notes) IS DISTINCT FROM ARRAY['NOTE-A','NOTE-B','NOTE-M','NOTE-U'] THEN RAISE EXCEPTION 'Owner note visibility failed'; END IF;
 IF (SELECT count(*) FROM v_current_temporal_events) <> 3 THEN RAISE EXCEPTION 'Owner current-event view visibility failed'; END IF;
 IF (SELECT count(*) FROM v_latest_indicators) <> 3 THEN RAISE EXCEPTION 'Owner latest-indicator view visibility failed'; END IF;
 IF (SELECT count(*) FROM v_open_forecasts) <> 3 THEN RAISE EXCEPTION 'Owner open-forecast view visibility failed'; END IF;
 IF (SELECT count(*) FROM v_upcoming_renewals) <> 3 THEN RAISE EXCEPTION 'Owner upcoming-renewal view visibility failed'; END IF;
END $test$;
RESET SESSION AUTHORIZATION;

SET SESSION AUTHORIZATION oih_test_a;
DO $test$
BEGIN
 IF (SELECT array_agg(id ORDER BY id) FROM decisions) IS DISTINCT FROM ARRAY['DEC-9999-001'] THEN RAISE EXCEPTION 'A decision leak'; END IF;
 IF (SELECT array_agg(id ORDER BY id) FROM projects) IS DISTINCT FROM ARRAY['PRJ-9999-001'] THEN RAISE EXCEPTION 'A project leak'; END IF;
 IF (SELECT array_agg(id ORDER BY id) FROM intelligence_notes) IS DISTINCT FROM ARRAY['NOTE-A'] THEN RAISE EXCEPTION 'A note leak'; END IF;
 IF (SELECT array_agg(event_id ORDER BY event_id) FROM temporal_events) IS DISTINCT FROM ARRAY['TEV-9999-0001'] THEN RAISE EXCEPTION 'A event leak'; END IF;
 IF (SELECT array_agg(obs_id ORDER BY obs_id) FROM indicators) IS DISTINCT FROM ARRAY['OBS-9999-0001'] THEN RAISE EXCEPTION 'A indicator leak'; END IF;
 IF (SELECT array_agg(forecast_id ORDER BY forecast_id) FROM forecasts) IS DISTINCT FROM ARRAY['FCST-9999-0001'] THEN RAISE EXCEPTION 'A forecast leak'; END IF;
 IF (SELECT array_agg(award_id ORDER BY award_id) FROM opportunity_awards) IS DISTINCT FROM ARRAY['AWD-9999-0001'] THEN RAISE EXCEPTION 'A award leak'; END IF;
 IF (SELECT array_agg(id ORDER BY id) FROM party_roles) IS DISTINCT FROM ARRAY['ROLE-9999-001'] THEN RAISE EXCEPTION 'A party-role leak'; END IF;
 IF (SELECT array_agg(event_id ORDER BY event_id) FROM v_current_temporal_events) IS DISTINCT FROM ARRAY['TEV-9999-0001'] THEN RAISE EXCEPTION 'A current-event view leak'; END IF;
 IF (SELECT array_agg(obs_id ORDER BY obs_id) FROM v_latest_indicators) IS DISTINCT FROM ARRAY['OBS-9999-0001'] THEN RAISE EXCEPTION 'A latest-indicator view leak'; END IF;
 IF (SELECT array_agg(forecast_id ORDER BY forecast_id) FROM v_open_forecasts) IS DISTINCT FROM ARRAY['FCST-9999-0001'] THEN RAISE EXCEPTION 'A open-forecast view leak'; END IF;
 IF (SELECT array_agg(award_id ORDER BY award_id) FROM v_upcoming_renewals) IS DISTINCT FROM ARRAY['AWD-9999-0001'] THEN RAISE EXCEPTION 'A upcoming-renewal view leak'; END IF;
 IF (SELECT count(*) FROM entities WHERE id = 'ENT-BUY-BD-TEST') <> 1 THEN RAISE EXCEPTION 'A shared entity catalog hidden'; END IF;
 IF (SELECT count(*) FROM people WHERE id = 'PER-BD-TEST') <> 1 THEN RAISE EXCEPTION 'A shared people catalog hidden'; END IF;
 IF (SELECT count(*) FROM ref_classification_codes WHERE standard_code = 'TEST_STD' AND code = 'A') <> 1 THEN RAISE EXCEPTION 'A shared classification catalog hidden'; END IF;
END $test$;
RESET SESSION AUTHORIZATION;

SET SESSION AUTHORIZATION oih_test_unmapped;
DO $test$
BEGIN
 IF EXISTS (SELECT 1 FROM decisions) OR EXISTS (SELECT 1 FROM projects) OR EXISTS (SELECT 1 FROM intelligence_notes) OR EXISTS (SELECT 1 FROM temporal_events) OR EXISTS (SELECT 1 FROM indicators) OR EXISTS (SELECT 1 FROM forecasts) OR EXISTS (SELECT 1 FROM opportunity_awards) OR EXISTS (SELECT 1 FROM party_roles) OR EXISTS (SELECT 1 FROM v_current_temporal_events) OR EXISTS (SELECT 1 FROM v_latest_indicators) OR EXISTS (SELECT 1 FROM v_open_forecasts) OR EXISTS (SELECT 1 FROM v_upcoming_renewals) THEN
  RAISE EXCEPTION 'Unmapped login acquired tenant or view scope';
 END IF;
END $test$;
RESET SESSION AUTHORIZATION;
ROLLBACK;
