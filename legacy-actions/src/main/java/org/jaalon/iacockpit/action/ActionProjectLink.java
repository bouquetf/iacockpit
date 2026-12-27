package org.jaalon.iacockpit.action;

import jakarta.persistence.*;
import java.io.Serializable;
import java.time.OffsetDateTime;
import java.util.Objects;
import java.util.UUID;

@Entity
@Table(name = "action_project_links")
public class ActionProjectLink {

    @EmbeddedId
    public Id id;

    @Column(name = "created_at")
    public OffsetDateTime createdAt;

    public ActionProjectLink() {
    }

    public ActionProjectLink(UUID actionId, UUID projectId) {
        this.id = new Id(actionId, projectId);
        this.createdAt = OffsetDateTime.now();
    }

    @Embeddable
    public static class Id implements Serializable {
        @java.io.Serial
        private static final long serialVersionUID = 6652490848959510315L;

        @Column(name = "action_id")
        public UUID actionId;
        @Column(name = "project_id")
        public UUID projectId;

        public Id() {
        }

        public Id(UUID actionId, UUID projectId) {
            this.actionId = actionId;
            this.projectId = projectId;
        }

        @Override
        public boolean equals(Object o) {
            if (this == o) return true;
            if (o == null || getClass() != o.getClass()) return false;
            Id id = (Id) o;
            return Objects.equals(actionId, id.actionId) && Objects.equals(projectId, id.projectId);
        }

        @Override
        public int hashCode() {
            return Objects.hash(actionId, projectId);
        }
    }
}
