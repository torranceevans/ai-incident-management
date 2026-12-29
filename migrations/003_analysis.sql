CREATE TABLE IF NOT EXISTS investigation (
    id uuid PRIMARY KEY,
    incident_id uuid NOT NULL REFERENCES incident(id),
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    report jsonb NOT NULL
);
CREATE INDEX IF NOT EXISTS latest_report ON investigation(incident_id,created_at DESC);
