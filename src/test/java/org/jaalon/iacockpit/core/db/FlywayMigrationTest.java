package org.jaalon.iacockpit.core.db;

import io.quarkus.test.junit.QuarkusTest;
import jakarta.inject.Inject;
import jakarta.persistence.EntityManager;
import org.hibernate.Session;
import org.junit.jupiter.api.Test;

import java.sql.ResultSet;
import java.util.HashSet;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertTrue;

@QuarkusTest
public class FlywayMigrationTest {

    @Inject
    EntityManager entityManager;

    @Test
    public void testMigrationApplied() {
        Set<String> tables = new HashSet<>();
        entityManager.unwrap(Session.class).doWork(connection -> {
            try (ResultSet resultSet = connection.getMetaData().getTables(
                    connection.getCatalog(), connection.getSchema(), "%", new String[]{"TABLE"})) {
                while (resultSet.next()) {
                    tables.add(resultSet.getString("TABLE_NAME"));
                }
            }
            try (ResultSet columns = connection.getMetaData().getColumns(
                    connection.getCatalog(), connection.getSchema(), "idempotency_keys", "actor_id")) {
                assertTrue(columns.next(), "Migration V1.3.0 must add idempotency_keys.actor_id");
            }
        });
        for (String table : Set.of("audit_log", "projects", "idempotency_keys",
                "mutation_events", "actions", "action_planning", "action_project_links")) {
            assertTrue(tables.contains(table), () -> "Missing table after migration: " + table);
        }
    }
}
