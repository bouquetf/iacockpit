package org.jaalon.iacockpit.modeling;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.type.SqlTypes;

import java.util.UUID;

@Entity
@Table(name = "model_drafts")
class ModelDraftEntity {
    @Id
    UUID id;

    @Column(name = "project_id", nullable = false)
    UUID projectId;

    @JdbcTypeCode(SqlTypes.JSON)
    @Column(nullable = false)
    ModelDraft document;

    protected ModelDraftEntity() {}

    ModelDraftEntity(ModelDraft draft) {
        id = draft.id();
        projectId = draft.projectId();
        document = draft;
    }
}
