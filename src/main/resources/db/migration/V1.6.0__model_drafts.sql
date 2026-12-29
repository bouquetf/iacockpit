CREATE TABLE model_drafts (
    id UUID PRIMARY KEY,
    project_id UUID NOT NULL REFERENCES projects(id),
    document JSONB NOT NULL
);

CREATE INDEX idx_model_drafts_project_id ON model_drafts(project_id);
