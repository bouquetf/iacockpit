package org.jaalon.iacockpit.gateway;

import io.quarkus.narayana.jta.QuarkusTransaction;
import io.restassured.response.Response;
import jakarta.inject.Inject;
import jakarta.persistence.EntityManager;
import jakarta.ws.rs.WebApplicationException;
import org.jaalon.iacockpit.audit.AuditService;
import org.jaalon.iacockpit.core.idempotency.IdempotencyService;
import org.junit.jupiter.api.RepeatedTest;
import org.junit.jupiter.api.Test;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;

import static io.restassured.RestAssured.given;
import static org.hamcrest.CoreMatchers.is;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

abstract class MutationAssertions {
    @Inject
    EntityManager db;

    @Inject
    AuditService audit;

    @Inject
    IdempotencyService results;

    private static final String SEVEN = "\"7\"";
    private static final String EIGHT = "\"8\"";

    private UUID seed() {
        UUID id = UUID.randomUUID();
        QuarkusTransaction.requiringNew().run(() -> {
            db.createNativeQuery("""
                insert into actions (id, title, state, revision, owner_id)
                values (?1, 'Original', 'OPEN', 7, 'local-admin')
                """).setParameter(1, id).executeUpdate();
            db.createNativeQuery("""
                insert into projects (id, name, status, owner_id)
                values (?1, 'Secondary', 'ACTIVE', 'local-admin')
                """).setParameter(1, id).executeUpdate();
        });
        return id;
    }

    private static String path(UUID id) {
        return "/api/v1/actions/" + id;
    }

    private static Response patch(UUID id, String title) {
        return given().header("If-Match", SEVEN).header("Idempotency-Key", title + id)
            .contentType("application/json").body(Map.of("title", title)).patch(path(id));
    }

    @RepeatedTest(10)
    void patchWinsAgainstAnotherAliasAtRevisionSeven() throws Exception {
        UUID id = seed();
        var ready = new CountDownLatch(1);
        var release = new CountDownLatch(1);
        var auditSpy = GatewayTest.installSpy(audit);
        doAnswer(call -> {
            ready.countDown();
            if (!release.await(10, TimeUnit.SECONDS)) throw new AssertionError("PATCH timed out");
            return call.callRealMethod();
        }).when(auditSpy).log(eq("LINK_ADDED"), eq("action/" + id), anyString());

        String body;
        try (var pool = Executors.newSingleThreadExecutor()) {
            var link = pool.submit(() -> given().header("If-Match", SEVEN).header("Idempotency-Key", "link" + id)
                .contentType("application/json").body(Map.of("projectId", id)).post(path(id) + "/project-links"));
            try {
                assertTrue(ready.await(10, TimeUnit.SECONDS));
                body = patch(id, "Private").then().statusCode(200).header("ETag", EIGHT)
                    .body("revision", is(8)).body("title", is("Private")).extract().asString();
            } finally {
                release.countDown();
            }
            link.get(10, TimeUnit.SECONDS).then().statusCode(412).header("ETag", EIGHT);
        }
        patch(id, "Private").then().statusCode(200).header("ETag", EIGHT).body(is(body));
        given().get(path(id)).then().statusCode(200).header("ETag", EIGHT).body("title", is("Private"));
        assertEffects(id, 1);
    }

    @Test
    void failureAfterFlushingEverythingRollsBackAndAllowsRetry() {
        UUID id = seed();
        var fail = new AtomicBoolean(true);
        var resultsSpy = GatewayTest.installSpy(results);
        doAnswer(call -> {
            var response = call.callRealMethod();
            if (fail.getAndSet(false)) {
                db.flush();
                assertEffects(id, 1);
                throw new WebApplicationException(503);
            }
            return response;
        }).when(resultsSpy).save(any(), eq(200), any(), eq(8L), isNull());
        patch(id, "Private").then().statusCode(503).body(is(""));
        assertEffects(id, 0);
        given().get(path(id)).then().statusCode(200).header("ETag", SEVEN).body("title", is("Original"));
        String body = patch(id, "Private").then().statusCode(200).header("ETag", EIGHT).extract().asString();
        assertEffects(id, 1);
        patch(id, "Private").then().statusCode(200).header("ETag", EIGHT).body(is(body));
        assertEffects(id, 1);
    }

    @Test
    void unchangedPatchRemainsReplayableAfterLaterMutation() {
        UUID id = seed();
        String original = patch(id, "Original").then().statusCode(200).header("ETag", SEVEN).extract().asString();
        assertEffects(id, 0);
        patch(id, "Private").then().statusCode(200).header("ETag", EIGHT);
        patch(id, "Original").then().statusCode(200).header("ETag", SEVEN).body(is(original));
        assertEquals(1, count("select count(*) from idempotency_keys where key = ?1", "Original" + id));
        assertEffects(id, 1);
    }

    private void assertEffects(UUID id, int mutations) {
        assertEquals(0, count("select count(*) from action_project_links where action_id = ?1", id));
        assertEquals(mutations, count("""
            select count(*) from idempotency_keys where key in (concat('Private', ?1), concat('link', ?1))
            """, id));
        assertEquals(mutations, count("select count(*) from audit_log where resource = ?1", "action/" + id));
        assertEquals(mutations, count("""
            select count(*) from audit_log where resource = ?1 and action = 'UPDATE' and actor_id = 'local-admin'
            and details not like '%Private%' and details not like '%Original%'
            """, "action/" + id));
        assertEquals(mutations, count("select count(*) from mutation_events where resource_id = ?1", id));
        assertEquals(mutations, count("""
            select count(*) from mutation_events
            where resource_id = ?1 and resource_kind = 'ACTION' and revision = 8 and operation = 'UPDATE'
            """, id));
    }

    private int count(String sql, Object argument) {
        return ((Number) db.createNativeQuery(sql).setParameter(1, argument).getSingleResult()).intValue();
    }
}
