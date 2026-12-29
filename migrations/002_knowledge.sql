CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS runbook_chunk (
    source text NOT NULL,
    part smallint NOT NULL,
    title text NOT NULL,
    body text NOT NULL,
    embedding vector(512) NOT NULL,
    PRIMARY KEY(source,part)
);
