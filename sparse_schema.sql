CREATE TABLE IF NOT EXISTS knowledge.active_versions (
    tenant_id TEXT NOT NULL,
    access_group TEXT NOT NULL,
    version TEXT NOT NULL,

    PRIMARY KEY (tenant_id, access_group),

    FOREIGN KEY (tenant_id, access_group, version)
        REFERENCES knowledge.versions
        (tenant_id, access_group, version)
);

GRANT SELECT, INSERT, UPDATE
ON knowledge.active_versions TO ledger_ingest;

GRANT SELECT
ON knowledge.active_versions TO ledger_search;