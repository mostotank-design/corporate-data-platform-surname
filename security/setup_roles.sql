-- Run as the existing database administrator (corporate_user).
-- Set role passwords interactively with psql's \password command; never put them here.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'corporate_reader') THEN
        CREATE ROLE corporate_reader NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'app_reader') THEN
        CREATE ROLE app_reader LOGIN;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'grafana_reader') THEN
        CREATE ROLE grafana_reader LOGIN;
    END IF;
END
$$;

GRANT CONNECT ON DATABASE corporate TO corporate_reader;
GRANT USAGE ON SCHEMA public TO corporate_reader;
GRANT SELECT ON TABLE public.companies TO corporate_reader;
GRANT corporate_reader TO app_reader;
GRANT corporate_reader TO grafana_reader;
