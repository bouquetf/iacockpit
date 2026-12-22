package org.jaalon.iacockpit.audit;

import io.quarkus.narayana.jta.QuarkusTransaction;
import io.quarkus.test.junit.QuarkusTest;
import jakarta.inject.Inject;
import jakarta.persistence.EntityManager;
import org.hibernate.Session;
import org.junit.jupiter.api.Test;

import java.sql.Types;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;

@QuarkusTest
class AuditLogTest {

    @Inject
    EntityManager entityManager;

    @Test
    void identifierMatchesPostgresSerial() {
        var idType = entityManager.getMetamodel().entity(AuditLog.class).getIdType().getJavaType();
        entityManager.unwrap(Session.class).doWork(connection -> {
            try (var statement = connection.prepareStatement("select id from audit_log where false");
                 var result = statement.executeQuery()) {
                var metadata = result.getMetaData();
                assertEquals(Types.INTEGER, metadata.getColumnType(1));
                assertEquals(metadata.getColumnClassName(1), idType.getName());
            }
        });
    }

    @Test
    void rollbackPreservesEarlierEntriesAndAllowsAnotherInsert() {
        String resource = "project/" + UUID.randomUUID();
        try {
            var first = QuarkusTransaction.requiringNew().call(() -> insert(resource, "original"));
            AuditLog discarded;
            QuarkusTransaction.begin();
            try {
                discarded = insert(resource, "discarded");
            } finally {
                QuarkusTransaction.rollback();
            }
            var next = QuarkusTransaction.requiringNew().call(() -> insert(resource, "next"));
            assertNotEquals(first.id, next.id);
            QuarkusTransaction.requiringNew().run(() -> {
                assertEquals("original", entityManager.find(AuditLog.class, first.id).details);
                assertNull(entityManager.find(AuditLog.class, discarded.id));
                assertEquals("next", entityManager.find(AuditLog.class, next.id).details);
            });
        } finally {
            QuarkusTransaction.requiringNew().run(() -> entityManager
                    .createQuery("delete from AuditLog a where a.resource = :resource")
                    .setParameter("resource", resource).executeUpdate());
        }
    }

    private AuditLog insert(String resource, String details) {
        var entry = new AuditLog("test", "UPDATE", resource, details);
        entityManager.persist(entry);
        entityManager.flush();
        assertNotNull(entry.id);
        return entry;
    }
}
