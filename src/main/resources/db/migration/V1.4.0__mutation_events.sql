CREATE TABLE mutation_events (
    resource_kind VARCHAR(32) NOT NULL,
    resource_id UUID NOT NULL,
    revision BIGINT NOT NULL,
    operation VARCHAR(32) NOT NULL,
    occurred_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (resource_kind, resource_id, revision)
);
