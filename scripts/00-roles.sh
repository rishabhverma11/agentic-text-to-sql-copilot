#!/bin/sh
set -eu
psql -v ON_ERROR_STOP=1 --username "${POSTGRES_USER:-postgres}" --dbname "$POSTGRES_DB" \
  -v reader_password="$LEDGER_READER_PASSWORD" \
  -v ingest_password="$LEDGER_INGEST_PASSWORD" \
  -v search_password="$LEDGER_SEARCH_PASSWORD" <<'SQL'
SELECT format('CREATE ROLE ledger_reader LOGIN PASSWORD %L', :'reader_password')
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname='ledger_reader') \gexec
SELECT format('CREATE ROLE ledger_ingest LOGIN PASSWORD %L', :'ingest_password')
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname='ledger_ingest') \gexec
SELECT format('CREATE ROLE ledger_search LOGIN PASSWORD %L', :'search_password')
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname='ledger_search') \gexec
SQL
