package org.jaalon.iacockpit.core.idempotency;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.time.OffsetDateTime;

@Entity
@Table(name = "idempotency_keys")
public class IdempotencyKey {

    @Id
    public String key;

    @Column(name = "actor_id")
    public String actorId;

    @Column(nullable = false)
    public String method;

    @Column(nullable = false)
    public String path;

    @Column(name = "request_hash")
    public String requestHash;

    @Column(name = "response_status", nullable = false)
    public int responseStatus;

    @Column(name = "response_body")
    public String responseBody;

    @Column(name = "response_headers")
    public String responseHeaders;

    @Column(name = "created_at")
    public OffsetDateTime createdAt;

    public IdempotencyKey() {
    }

    public IdempotencyKey(String key, String method, String path, String requestHash, int responseStatus, String responseBody, String responseHeaders) {
        this.key = key;
        this.method = method;
        this.path = path;
        this.requestHash = requestHash;
        this.responseStatus = responseStatus;
        this.responseBody = responseBody;
        this.responseHeaders = responseHeaders;
        this.createdAt = OffsetDateTime.now();
    }
}
