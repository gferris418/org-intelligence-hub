\set ON_ERROR_STOP on
-- Apply only to reviewed v13 database as schema owner; stage login mappings before enabling clients.
BEGIN;
-- v15 compatibility on v13: authenticated owner login + scoped service logins.
-- Never trust a client-set GUC.
CREATE SCHEMA IF NOT EXISTS oih_security;
REVOKE ALL ON SCHEMA oih_security FROM PUBLIC;
GRANT USAGE ON SCHEMA oih_security TO PUBLIC;
CREATE TABLE IF NOT EXISTS oih_security.login_scope (
    login_name name PRIMARY KEY,
    company_id text NOT NULL REFERENCES public.own_companies(id)
);
REVOKE ALL ON oih_security.login_scope FROM PUBLIC;
CREATE TABLE IF NOT EXISTS oih_security.owner_logins (login_name name PRIMARY KEY);
REVOKE ALL ON oih_security.owner_logins FROM PUBLIC;
CREATE OR REPLACE FUNCTION oih_security.is_owner()
RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog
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

-- Align legacy v13 company-status constraint with canonical registry statuses.
ALTER TABLE public.own_companies DROP CONSTRAINT IF EXISTS own_companies_status_check;
ALTER TABLE public.own_companies ADD CONSTRAINT own_companies_status_check
    CHECK (status IN ('active', 'inactive', 'planned', 'unknown'));
ALTER TABLE public.own_companies ALTER COLUMN status SET DEFAULT 'unknown';
COMMIT;
