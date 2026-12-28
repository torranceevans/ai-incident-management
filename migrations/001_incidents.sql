CREATE TABLE IF NOT EXISTS incident (
    id uuid PRIMARY KEY,
    peer text NOT NULL CHECK (peer IN ('inventory','payment')),
    symptom text NOT NULL CHECK (symptom IN ('timeout','http_error','transport_error','invalid_response','latency')),
    severity text NOT NULL CHECK (severity IN ('high','medium')),
    status text NOT NULL CHECK (status IN ('open','investigating','resolved')),
    opened_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    window_start timestamptz NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS one_active_alert
 ON incident(peer, symptom, window_start) WHERE status <> 'resolved';
CREATE TABLE IF NOT EXISTS observation (
    correlation_id uuid PRIMARY KEY,
    incident_id uuid REFERENCES incident(id),
    observed_at timestamptz NOT NULL,
    received_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    trace jsonb NOT NULL
);
CREATE INDEX IF NOT EXISTS evidence_lookup ON observation(incident_id, observed_at);
CREATE TABLE IF NOT EXISTS transition (
    sequence bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    incident_id uuid NOT NULL REFERENCES incident(id),
    status text NOT NULL CHECK (status IN ('open','investigating','resolved')),
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE OR REPLACE FUNCTION immutable_record() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'append-only record';
END $$;
CREATE OR REPLACE TRIGGER protect_observation BEFORE UPDATE OR DELETE ON observation
FOR EACH ROW EXECUTE FUNCTION immutable_record();
CREATE OR REPLACE TRIGGER protect_transition BEFORE UPDATE OR DELETE ON transition
FOR EACH ROW EXECUTE FUNCTION immutable_record();
