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
ROLLBACK;
