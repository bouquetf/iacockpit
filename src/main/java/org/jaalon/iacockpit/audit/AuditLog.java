package org.jaalon.iacockpit.audit;

import jakarta.persistence.*;
import java.time.OffsetDateTime;

@Entity
@Table(name = "audit_log")
public class AuditLog {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Integer id;

    @Column(name = "timestamp")
    public OffsetDateTime timestamp;

    @Column(name = "actor_id", nullable = false)
    public String actorId;

    @Column(name = "action", nullable = false)
    public String action;

    @Column(name = "resource", nullable = false)
    public String resource;

    @Column(name = "details")
    public String details;

    public AuditLog() {
    }

    public AuditLog(String actorId, String action, String resource, String details) {
        this.actorId = actorId;
        this.action = action;
        this.resource = resource;
        this.details = details;
        this.timestamp = OffsetDateTime.now();
    }
}
