package org.jaalon.iacockpit.gateway;

import io.quarkus.narayana.jta.QuarkusTransaction;
import io.quarkus.test.junit.QuarkusTest;
import io.quarkus.test.junit.QuarkusTestProfile;
import io.quarkus.test.junit.TestProfile;
import jakarta.enterprise.inject.Instance;
import jakarta.inject.Inject;
import org.eclipse.microprofile.config.inject.ConfigProperty;
import org.flywaydb.core.Flyway;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.TestInstance;

import javax.sql.DataSource;
import java.sql.SQLException;
import java.util.Map;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;

@QuarkusTest
@TestProfile(UpgradedMutationTest.Upgrade.class)
@TestInstance(TestInstance.Lifecycle.PER_CLASS)
public class UpgradedMutationTest extends MutationAssertions {
    public static class Upgrade implements QuarkusTestProfile {
        private static final String SCHEMA = "upgrade_" + UUID.randomUUID().toString().replace("-", "");

        @Override
        public Map<String, String> getConfigOverrides() {
            return Map.of("test.upgrade.schema", SCHEMA,
                "quarkus.datasource.jdbc.new-connection-sql", "SET search_path TO " + SCHEMA,
                "quarkus.flyway.migrate-at-start", "false");
        }
    }

    @Inject
    Instance<DataSource> source;

    @Inject
    @ConfigProperty(name = "test.upgrade.schema")
    String schema;

    private DataSource dataSource;
    private String schemaCreated;

    @AfterAll
    void dropUpgradeSchema() throws SQLException {
        if (schemaCreated != null) {
            try (var connection = dataSource.getConnection(); var statement = connection.createStatement()) {
                statement.execute("DROP SCHEMA " + schemaCreated + " CASCADE");
            }
        }
    }

    @BeforeAll
    void upgradeExistingDatabase() throws SQLException {
        assertTrue(schema.matches("upgrade_[a-f0-9]{32}"));
        dataSource = source.get();
        try (var connection = dataSource.getConnection(); var statement = connection.createStatement()) {
            var identifier = statement.enquoteIdentifier(schema, true);
            statement.execute("CREATE SCHEMA " + identifier);
            schemaCreated = identifier;
            assertEquals(schema, connection.getSchema());
        }
        var baseline = Flyway.configure().dataSource(dataSource).schemas(schema).target("1.3.0").load();
        assertNull(baseline.info().current());
        baseline.migrate();
        assertEquals("1.3.0", baseline.info().current().getVersion().getVersion());
        try (var connection = dataSource.getConnection(); var statement = connection.createStatement()) {
            statement.executeUpdate("""
                insert into idempotency_keys(key, method, path, response_status, response_body, actor_id)
                values ('historic', 'PATCH', 'old', 200, '{"revision":7}', 'local-admin')
                """);
            statement.executeUpdate("""
                insert into actions (id, title, state, revision, owner_id)
                values (gen_random_uuid(), 'Historic', 'OPEN', 7, 'local-admin')
                """);
        }
        var migrated = Flyway.configure().dataSource(dataSource).schemas(schema).load().migrate();
        assertEquals(4, migrated.migrationsExecuted);
        assertEquals("1.7.0", migrated.targetSchemaVersion);
        QuarkusTransaction.requiringNew().run(() -> {
            assertEquals(schema, db.createNativeQuery("select current_schema()").getSingleResult());
            assertEquals("{\"revision\":7}", db.createNativeQuery(
                "select response_body from idempotency_keys where key = 'historic'").getSingleResult());
            assertEquals("Historic", db.createNativeQuery("select title from actions where revision = 7").getSingleResult());
            assertEquals(0L, db.createNativeQuery("select count(*) from mutation_events").getSingleResult());
            assertEquals("jsonb", db.createNativeQuery("""
                select data_type from information_schema.columns
                where table_schema = current_schema() and table_name = 'model_drafts' and column_name = 'document'
                """).getSingleResult());
            assertEquals(0L, db.createNativeQuery("select count(*) from model_drafts").getSingleResult());
            assertEquals(0L, db.createNativeQuery("select count(*) from instruction_journal").getSingleResult());
            assertEquals("jsonb", db.createNativeQuery("""
                select data_type from information_schema.columns
                where table_schema = current_schema() and table_name = 'instruction_journal' and column_name = 'journal'
                """).getSingleResult());
        });
    }
}
