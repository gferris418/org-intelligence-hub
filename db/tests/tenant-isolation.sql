\set ON_ERROR_STOP on
BEGIN;
CREATE ROLE oih_test_unmapped NOLOGIN;
GRANT SELECT ON public.opportunities TO oih_test_unmapped;
SET SESSION AUTHORIZATION oih_test_unmapped;
SELECT set_config('app.own_company_id', '__ADMIN__', true);
DO $test$
BEGIN
  IF oih_security.company_id() IS NOT NULL THEN
    RAISE EXCEPTION 'Unmapped login acquired company scope';
  END IF;
  IF EXISTS (SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND policyname = 'tenant_isolation' AND (qual LIKE '%current_setting%' OR with_check LIKE '%current_setting%')) THEN
    RAISE EXCEPTION 'Tenant policy trusts mutable session configuration';
  END IF;
END
$test$;
RESET SESSION AUTHORIZATION;
ROLLBACK;
