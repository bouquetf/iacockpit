package org.jaalon.iacockpit.action;

import jakarta.persistence.*;
import java.time.OffsetDateTime;
import java.util.UUID;

@Entity
@Table(name = "actions")
public class Action {

    @Id
    public UUID id;

    @Column(nullable = false)
    public String title;

    public String description;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    public ActionState state;

    @Column(name = "primary_project_id")
    public UUID primaryProjectId;

    @Transient
    private String primaryProjectOwnerId;

    @Version
    @Column(nullable = false)
    public Long revision;

    @Column(name = "owner_id", nullable = false)
    public String ownerId;

    @Column(name = "created_at")
    public OffsetDateTime createdAt;

    @Column(name = "updated_at")
    public OffsetDateTime updatedAt;

    @OneToOne(mappedBy = "action", cascade = CascadeType.ALL)
    public ActionPlanning planning;

    public Action() {
    }

    public Action(UUID id, String title, String description, String ownerId, UUID primaryProjectId) {
        this.id = id;
        this.title = title;
        this.description = description;
        this.ownerId = ownerId;
        this.primaryProjectId = primaryProjectId;
        this.state = ActionState.OPEN;
        this.createdAt = OffsetDateTime.now();
        this.updatedAt = OffsetDateTime.now();
    }

    // Keep ownership and the visible reference in the same statement snapshot, including linked lists.
    @Access(AccessType.PROPERTY)
    @org.hibernate.annotations.Formula("(select p.owner_id from projects p where p.id = primary_project_id)")
    protected String getPrimaryProjectOwnerId() {
        return primaryProjectOwnerId;
    }

    protected void setPrimaryProjectOwnerId(String primaryProjectOwnerId) {
        this.primaryProjectOwnerId = primaryProjectOwnerId;
    }

    @PreUpdate
    protected void onUpdate() {
        updatedAt = OffsetDateTime.now();
    }
}
