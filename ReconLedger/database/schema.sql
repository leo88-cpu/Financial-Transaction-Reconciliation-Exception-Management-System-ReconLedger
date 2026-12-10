-- ReconLedger PostgreSQL schema. Run in pgAdmin Query Tool while connected
-- to the reconledger_db database. Safe to run again for an existing schema.
CREATE TABLE IF NOT EXISTS app_users (
    user_id BIGSERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL,
    password_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'analyst'
        CHECK (role IN ('admin','analyst','viewer')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_app_users_email_lower ON app_users (LOWER(email));

CREATE TABLE IF NOT EXISTS data_sources (
    source_id BIGSERIAL PRIMARY KEY,
    source_name VARCHAR(120) NOT NULL,
    source_type VARCHAR(20) NOT NULL CHECK (source_type IN ('internal','gateway','bank')),
    created_by BIGINT REFERENCES app_users(user_id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (source_name, source_type)
);
CREATE TABLE IF NOT EXISTS import_batches (
    batch_id BIGSERIAL PRIMARY KEY,
    source_id BIGINT NOT NULL REFERENCES data_sources(source_id),
    file_name VARCHAR(255) NOT NULL,
    imported_by BIGINT REFERENCES app_users(user_id) ON DELETE SET NULL,
    total_records INTEGER NOT NULL DEFAULT 0,
    rejected_records INTEGER NOT NULL DEFAULT 0,
    imported_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
ALTER TABLE import_batches ADD COLUMN IF NOT EXISTS rejected_records INTEGER NOT NULL DEFAULT 0;

CREATE UNIQUE INDEX IF NOT EXISTS idx_data_sources_name_type ON data_sources(source_name, source_type);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id BIGSERIAL PRIMARY KEY,
    source_id BIGINT NOT NULL REFERENCES data_sources(source_id),
    batch_id BIGINT REFERENCES import_batches(batch_id) ON DELETE SET NULL,
    source_transaction_id VARCHAR(150),
    transaction_date DATE NOT NULL,
    amount NUMERIC(14,2) NOT NULL,
    currency CHAR(3) NOT NULL,
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_transactions_source ON transactions(source_id);
CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(transaction_date);
CREATE INDEX IF NOT EXISTS idx_transactions_reference ON transactions(source_transaction_id);
CREATE INDEX IF NOT EXISTS idx_transactions_amount ON transactions(amount);

CREATE TABLE IF NOT EXISTS reconciliation_runs (
    run_id BIGSERIAL PRIMARY KEY,
    started_by BIGINT REFERENCES app_users(user_id) ON DELETE SET NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'running' CHECK (status IN ('running','completed','failed')),
    started_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMPTZ,
    summary JSONB NOT NULL DEFAULT '{}'::jsonb
);
ALTER TABLE reconciliation_runs ADD COLUMN IF NOT EXISTS summary JSONB NOT NULL DEFAULT '{}'::jsonb;

CREATE TABLE IF NOT EXISTS reconciliation_matches (
    match_id BIGSERIAL PRIMARY KEY,
    run_id BIGINT NOT NULL REFERENCES reconciliation_runs(run_id) ON DELETE CASCADE,
    internal_transaction_id BIGINT NOT NULL REFERENCES transactions(transaction_id),
    external_transaction_id BIGINT NOT NULL REFERENCES transactions(transaction_id),
    match_type VARCHAR(20) NOT NULL CHECK (match_type IN ('exact','approximate')),
    confidence NUMERIC(5,2) CHECK (confidence BETWEEN 0 AND 100),
    matched_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (internal_transaction_id <> external_transaction_id),
    UNIQUE (run_id, internal_transaction_id, external_transaction_id)
);
CREATE TABLE IF NOT EXISTS exceptions (
    exception_id BIGSERIAL PRIMARY KEY,
    run_id BIGINT REFERENCES reconciliation_runs(run_id) ON DELETE CASCADE,
    internal_transaction_id BIGINT REFERENCES transactions(transaction_id),
    external_transaction_id BIGINT REFERENCES transactions(transaction_id),
    exception_type VARCHAR(30) NOT NULL CHECK (exception_type IN
        ('missing_internal','missing_external','amount_mismatch','date_mismatch','duplicate')),
    status VARCHAR(20) NOT NULL DEFAULT 'open' CHECK (status IN ('open','investigating','resolved','ignored')),
    assigned_to BIGINT REFERENCES app_users(user_id) ON DELETE SET NULL,
    resolution_note TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMPTZ,
    CHECK (internal_transaction_id IS NOT NULL OR external_transaction_id IS NOT NULL)
);
CREATE INDEX IF NOT EXISTS idx_exceptions_status ON exceptions(status);

CREATE TABLE IF NOT EXISTS audit_logs (
    audit_id BIGSERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES app_users(user_id) ON DELETE SET NULL,
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(100) NOT NULL,
    entity_id BIGINT,
    details JSONB NOT NULL DEFAULT '{}'::jsonb,
    ip_address INET,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_logs(created_at DESC);

-- Optional starter sources are added after an admin account is created:
-- INSERT INTO data_sources (source_name, source_type, created_by)
-- SELECT 'Internal Ledger','internal',user_id FROM app_users
-- WHERE role='admin' ORDER BY user_id LIMIT 1
-- ON CONFLICT (source_name, source_type) DO NOTHING;
