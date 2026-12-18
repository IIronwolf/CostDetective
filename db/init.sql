CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS billing_records (
    id SERIAL PRIMARY KEY,
    scenario_id TEXT NOT NULL,
    date DATE NOT NULL,
    service TEXT NOT NULL,
    cost_usd NUMERIC(12, 4) NOT NULL
);

CREATE TABLE IF NOT EXISTS incident_chunks (
    id SERIAL PRIMARY KEY,
    doc_id TEXT NOT NULL,
    source TEXT NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    embedding vector(384) NOT NULL,
    UNIQUE (doc_id, content)
);

CREATE INDEX IF NOT EXISTS idx_billing_scenario_date
    ON billing_records (scenario_id, date);

CREATE INDEX IF NOT EXISTS idx_incident_embedding
    ON incident_chunks USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 10);
