\set ON_ERROR_STOP on
BEGIN;
DO $test$
BEGIN
 IF to_regclass('oih_context.nodes') IS NULL THEN
  RAISE EXCEPTION 'contextual identity persistence is missing';
 END IF;
END $test$;

-- Synthetic-only fixture, rolled back even on success.
CREATE TEMP TABLE ctx_fixture (key text PRIMARY KEY, uid text NOT NULL UNIQUE);
INSERT INTO ctx_fixture VALUES
 ('a','OIH-9900000001-BUY-GLB-FIXTURE-A'), ('b','OIH-9900000002-OWN-GLB-FIXTURE-B'),
 ('finance','OIH-9900000003-FUNC-GLB-FINANCE'), ('unit-a','OIH-9900000004-UNIT-GLB-FINANCE-A'),
 ('unit-b','OIH-9900000005-UNIT-GLB-FINANCE-B'), ('person','OIH-9900000006-PER-GLB-PERSON'),
 ('definition','OIH-9900000007-AGT-GLB-DEFINITION'), ('agent','OIH-9900000008-INS-GLB-INSTANCE'),
 ('context','OIH-9900000009-CTX-GLB-CONTRACT'), ('buyer','OIH-9900000010-RLD-GLB-BUYER'),
 ('supplier','OIH-9900000011-RLD-GLB-SUPPLIER'), ('researcher','OIH-9900000012-RLD-GLB-RESEARCHER'),
 ('assignment-a','OIH-9900000013-ROLE-GLB-A'), ('assignment-b','OIH-9900000014-ROLE-GLB-B'),
 ('assignment-c','OIH-9900000015-ROLE-GLB-C'), ('assignment-bad','OIH-9900000016-ROLE-GLB-BAD'),
 ('revision-a1','OIH-9900000017-REV-GLB-A1'), ('revision-b1','OIH-9900000018-REV-GLB-B1'),
 ('revision-a2','OIH-9900000019-REV-GLB-A2'), ('revision-b2','OIH-9900000020-REV-GLB-B2'),
 ('revision-c1','OIH-9900000021-REV-GLB-C1'), ('revision-bad','OIH-9900000022-REV-GLB-BAD');
CREATE FUNCTION pg_temp.ctx_id(p_key text) RETURNS text LANGUAGE sql STABLE AS
 'SELECT uid FROM pg_temp.ctx_fixture WHERE key=p_key';

INSERT INTO public.own_companies(id,name) VALUES ('OWN-BD-CTX-B','Synthetic owner company');
INSERT INTO oih_context.nodes(uid,kind,name,source_ref)
VALUES (pg_temp.ctx_id('a'),'organization','Company A','fixture'),
       (pg_temp.ctx_id('b'),'organization','Company B','fixture'),
       (pg_temp.ctx_id('finance'),'function','Finance','fixture'),
       (pg_temp.ctx_id('person'),'person','Synthetic person','fixture'),
       (pg_temp.ctx_id('definition'),'agent_definition','Synthetic definition','fixture'),
       (pg_temp.ctx_id('buyer'),'role_definition','Buyer','fixture'),
       (pg_temp.ctx_id('supplier'),'role_definition','Supplier','fixture'),
       (pg_temp.ctx_id('researcher'),'role_definition','Researcher','fixture');
INSERT INTO oih_context.nodes(uid,kind,name,source_ref,parent_uid,function_uid)
VALUES (pg_temp.ctx_id('unit-a'),'unit','Finance','fixture',pg_temp.ctx_id('a'),pg_temp.ctx_id('finance')),
       (pg_temp.ctx_id('unit-b'),'unit','Finance','fixture',pg_temp.ctx_id('b'),pg_temp.ctx_id('finance'));
INSERT INTO oih_context.nodes(uid,kind,name,source_ref,definition_uid,accountable_party_uid)
VALUES (pg_temp.ctx_id('agent'),'software_agent','Synthetic instance','fixture',pg_temp.ctx_id('definition'),pg_temp.ctx_id('b'));
INSERT INTO oih_context.nodes(uid,kind,name,source_ref,context_kind)
VALUES (pg_temp.ctx_id('context'),'context','Synthetic contract','fixture','contract');
INSERT INTO oih_context.nodes(uid,kind,source_ref)
SELECT uid, CASE WHEN key LIKE 'assignment-%' THEN 'assignment' ELSE 'revision' END, 'fixture'
FROM ctx_fixture WHERE key LIKE 'assignment-%' OR key LIKE 'revision-%';

INSERT INTO oih_context.aliases(alias,node_uid) VALUES
 ('ENT-BUY-BD-CTX-A',pg_temp.ctx_id('a')), ('OWN-BD-CTX-B',pg_temp.ctx_id('b')),
 ('RLD-BUYER',pg_temp.ctx_id('buyer')), ('RLD-SUPPLIER',pg_temp.ctx_id('supplier')),
 ('RLD-RESEARCHER',pg_temp.ctx_id('researcher'));
INSERT INTO oih_context.company_scopes(company_uid,native_id)
VALUES (pg_temp.ctx_id('b'),'OWN-BD-CTX-B');
INSERT INTO oih_context.role_definitions(role_uid,role_code,subject_kinds,scope_kinds) VALUES
 (pg_temp.ctx_id('buyer'),'RLD-BUYER',ARRAY['organization'],ARRAY['context']),
 (pg_temp.ctx_id('supplier'),'RLD-SUPPLIER',ARRAY['organization'],ARRAY['context']),
 (pg_temp.ctx_id('researcher'),'RLD-RESEARCHER',ARRAY['software_agent','person'],ARRAY['context']);
INSERT INTO oih_context.role_assignments(assignment_uid,subject_uid,role_uid,scope_uid,counterparty_uid,own_company_uid) VALUES
 (pg_temp.ctx_id('assignment-a'),pg_temp.ctx_id('a'),pg_temp.ctx_id('buyer'),pg_temp.ctx_id('context'),pg_temp.ctx_id('b'),pg_temp.ctx_id('b')),
 (pg_temp.ctx_id('assignment-b'),pg_temp.ctx_id('a'),pg_temp.ctx_id('supplier'),pg_temp.ctx_id('context'),pg_temp.ctx_id('b'),pg_temp.ctx_id('b')),
 (pg_temp.ctx_id('assignment-c'),pg_temp.ctx_id('agent'),pg_temp.ctx_id('researcher'),pg_temp.ctx_id('context'),NULL,pg_temp.ctx_id('b'));
INSERT INTO oih_context.role_revisions(revision_uid,assignment_uid,revision_no,valid_from,valid_to,recorded_at,status,evidence_ref) VALUES
 (pg_temp.ctx_id('revision-a1'),pg_temp.ctx_id('assignment-a'),1,'2026-01-01',NULL,'2026-01-01T00:00:00Z','confirmed','fixture'),
 (pg_temp.ctx_id('revision-b1'),pg_temp.ctx_id('assignment-b'),1,'2026-01-01',NULL,'2026-01-01T00:00:00Z','confirmed','fixture'),
 (pg_temp.ctx_id('revision-c1'),pg_temp.ctx_id('assignment-c'),1,'2026-01-01',NULL,'2026-01-01T00:00:00Z','confirmed','fixture'),
 (pg_temp.ctx_id('revision-a2'),pg_temp.ctx_id('assignment-a'),2,'2026-01-01','2026-03-01','2026-07-01T00:00:00Z','confirmed','fixture'),
 (pg_temp.ctx_id('revision-b2'),pg_temp.ctx_id('assignment-b'),2,'2026-01-01',NULL,'2026-08-01T00:00:00Z','retracted','fixture');

DO $test$
BEGIN
 IF (SELECT count(*) FROM oih_context.roles_as_of(pg_temp.ctx_id('a'),'2026-06-01','2026-06-15T00:00:00Z',pg_temp.ctx_id('b'))) <> 2 THEN
  RAISE EXCEPTION 'simultaneous buyer and supplier roles lost';
 END IF;
 IF (SELECT array_agg(role_uid) FROM oih_context.roles_as_of(pg_temp.ctx_id('a'),'2026-06-01','2026-07-15T00:00:00Z')) IS DISTINCT FROM ARRAY[pg_temp.ctx_id('supplier')] THEN
  RAISE EXCEPTION 'effective correction failed or older revision resurfaced';
 END IF;
 IF EXISTS (SELECT 1 FROM oih_context.roles_as_of(pg_temp.ctx_id('a'),'2026-06-01','2026-08-15T00:00:00Z')) THEN
  RAISE EXCEPTION 'retracted relationship resurfaced';
 END IF;
 IF (SELECT count(*) FROM oih_context.roles_as_of(pg_temp.ctx_id('agent'),'2026-06-01','2026-06-15T00:00:00Z')) <> 1 THEN
  RAISE EXCEPTION 'software agent assignment lost';
 END IF;
 IF (SELECT count(DISTINCT parent_uid) FROM oih_context.nodes WHERE name='Finance' AND kind='unit' AND function_uid=pg_temp.ctx_id('finance')) <> 2 THEN
  RAISE EXCEPTION 'same-name departments collapsed';
 END IF;
 IF (SELECT organization_uid FROM oih_context.legacy_organization_refs WHERE native_id='ENT-BUY-BD-CTX-A') IS DISTINCT FROM pg_temp.ctx_id('a') THEN
  RAISE EXCEPTION 'legacy alias compatibility failed';
 END IF;
 IF EXISTS (SELECT 1 FROM oih_context.roles_as_of(pg_temp.ctx_id('a'),'2026-02-01','2026-06-15T00:00:00Z',pg_temp.ctx_id('a'))) THEN
  RAISE EXCEPTION 'company filter leaked another scope';
 END IF;
 BEGIN
  INSERT INTO oih_context.role_assignments(assignment_uid,subject_uid,role_uid,scope_uid)
  VALUES (pg_temp.ctx_id('assignment-bad'),pg_temp.ctx_id('agent'),pg_temp.ctx_id('buyer'),pg_temp.ctx_id('context'));
  RAISE EXCEPTION 'software agent incorrectly accepted as commercial buyer';
 EXCEPTION WHEN check_violation THEN NULL;
 END;
 BEGIN
  INSERT INTO oih_context.role_assignments(assignment_uid,subject_uid,role_uid,scope_uid)
  VALUES (pg_temp.ctx_id('assignment-bad'),pg_temp.ctx_id('a'),pg_temp.ctx_id('buyer'),pg_temp.ctx_id('finance'));
  RAISE EXCEPTION 'function incorrectly accepted as transaction scope';
 EXCEPTION WHEN check_violation THEN NULL;
 END;
 BEGIN
  INSERT INTO oih_context.role_revisions(revision_uid,assignment_uid,revision_no,valid_from,recorded_at,status,evidence_ref)
  VALUES (pg_temp.ctx_id('revision-bad'),pg_temp.ctx_id('assignment-a'),4,'2026-01-01','2026-09-01T00:00:00Z','confirmed','fixture');
  RAISE EXCEPTION 'noncontiguous history accepted';
 EXCEPTION WHEN check_violation THEN NULL;
 END;
 BEGIN
  UPDATE oih_context.role_revisions SET evidence_ref='rewritten' WHERE revision_uid=pg_temp.ctx_id('revision-a1');
  RAISE EXCEPTION 'historical revision mutated';
 EXCEPTION WHEN check_violation THEN NULL;
 END;
 BEGIN
  DELETE FROM oih_context.role_revisions WHERE revision_uid=pg_temp.ctx_id('revision-a2');
  RAISE EXCEPTION 'historical revision deleted';
 EXCEPTION WHEN check_violation THEN NULL;
 END;
 BEGIN
  INSERT INTO oih_context.nodes(uid,kind,source_ref)
  VALUES ('OIH-9900000001-ORG-GLB-DUPLICATE','organization','fixture');
  RAISE EXCEPTION 'global serial reused';
 EXCEPTION WHEN unique_violation THEN NULL;
 END;
END $test$;
ROLLBACK;
\echo Contextual identity and role persistence regression passed.
