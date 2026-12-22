CREATE TABLE actions (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    state VARCHAR(50) NOT NULL,
    primary_project_id UUID REFERENCES projects(id),
    revision BIGINT NOT NULL DEFAULT 1,
    owner_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE action_planning (
    action_id UUID PRIMARY KEY REFERENCES actions(id) ON DELETE CASCADE,
    planned_date DATE,
    timezone VARCHAR(50),
    precision VARCHAR(50),
    status VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE action_project_links (
    action_id UUID NOT NULL REFERENCES actions(id) ON DELETE CASCADE,
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (action_id, project_id)
);

CREATE INDEX idx_actions_owner_id ON actions(owner_id);
CREATE INDEX idx_actions_primary_project_id ON actions(primary_project_id);
CREATE INDEX idx_action_project_links_project_id ON action_project_links(project_id);
