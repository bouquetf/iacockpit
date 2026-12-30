CREATE TABLE instruction_journal (
    project_id UUID NOT NULL REFERENCES projects(id),
    attempt_id UUID NOT NULL,
    journal JSONB NOT NULL,
    PRIMARY KEY (project_id, attempt_id)
);
