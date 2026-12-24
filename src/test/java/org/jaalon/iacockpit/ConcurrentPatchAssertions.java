package org.jaalon.iacockpit;

import io.restassured.http.ContentType;
import io.restassured.response.Response;
import jakarta.persistence.EntityManager;
import org.jaalon.iacockpit.audit.AuditService;

import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Supplier;

import static io.restassured.RestAssured.given;
import static org.hamcrest.CoreMatchers.is;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.Mockito.*;

public final class ConcurrentPatchAssertions {
    private ConcurrentPatchAssertions() {}

    public static void check(AuditService audit, EntityManager em, String type, String field) throws Exception {
        String collection = "/api/v1/" + type + "s";
        var created = given().header("Idempotency-Key", "create").contentType(ContentType.JSON)
            .body(Map.of(field, "Initial")).post(collection).then().statusCode(201).extract();
        String resource = type + "/" + created.path("id");
        String path = collection + "/" + created.path("id");
        String initial = created.header("ETag");

        assertEquals(0L, em.createQuery("""
            select count(a) from AuditLog a where a.resource = :resource and a.details like '%Initial%'
            """, Long.class).setParameter("resource", resource).getSingleResult());
        var result = race(audit, resource, () -> patch(path, initial, field, "Alpha"),
            () -> patch(path, initial, field, "Beta"));
        String winner = result.firstWon() ? "Alpha" : "Beta";
        var updated = result.response().then().body(field, is(winner)).extract();
        String current = updated.header("ETag");
        assertEquals(revision(initial) + 1, revision(current));
        patch(path, initial, field, winner).then().statusCode(200)
            .header("ETag", current).body(is(updated.asString()));
        given().get(path).then().statusCode(200).header("ETag", current).body(field, is(winner));
        assertEquals(1L, em.createQuery("""
            select count(a) from AuditLog a where a.action = 'UPDATE' and a.resource = :resource
            """, Long.class).setParameter("resource", resource).getSingleResult());
        assertEquals(0L, em.createQuery("""
            select count(a) from AuditLog a where a.resource = :resource
            and (a.details like '%Initial%' or a.details like '%Alpha%' or a.details like '%Beta%')
            """, Long.class).setParameter("resource", resource).getSingleResult());
        var unchanged = given().header("Idempotency-Key", "same").header("If-Match", current)
            .contentType(ContentType.JSON).body(Map.of(field, winner)).patch(path);
        unchanged.then().statusCode(200).header("ETag", current);
        assertEquals(List.of("CREATE", "UPDATE"), em.createNativeQuery("""
            select operation from mutation_events where resource_kind = ?1 and resource_id = ?2 order by revision
            """).setParameter(1, type.toUpperCase(Locale.ROOT))
            .setParameter(2, UUID.fromString(created.path("id"))).getResultList());
        assertEquals(1L, em.createQuery("""
            select count(a) from AuditLog a where a.action = 'UPDATE' and a.resource = :resource
            """, Long.class).setParameter("resource", resource).getSingleResult());
        var later = patch(path, current, field, "Later").then().statusCode(200).body(field, is("Later")).extract();
        assertEquals(revision(current) + 1, revision(later.header("ETag")));
    }

    public record Winner(boolean firstWon, Response response) {}

    public static Winner race(AuditService audit, String resource, Supplier<Response> left,
                              Supplier<Response> right) throws Exception {
        // Both transactions have accepted If-Match, but neither has flushed its changes.
        var barrier = new CyclicBarrier(2);
        var arrivals = new AtomicInteger();
        doAnswer(call -> {
            if (arrivals.incrementAndGet() <= 2) barrier.await(10, TimeUnit.SECONDS);
            return call.callRealMethod();
        }).when(audit).log(eq("UPDATE"), eq(resource), anyString());

        Response first;
        Response second;
        try (var pool = Executors.newFixedThreadPool(2)) {
            var a = pool.submit(left::get);
            var b = pool.submit(right::get);
            first = a.get(20, TimeUnit.SECONDS);
            second = b.get(20, TimeUnit.SECONDS);
        }
        assertEquals(2, arrivals.get());
        boolean firstWon = first.statusCode() == 200;
        var winner = firstWon ? first : second;
        winner.then().statusCode(200);
        (firstWon ? second : first).then().statusCode(412).header("ETag", winner.header("ETag"));
        return new Winner(firstWon, winner);
    }

    public static long revision(String etag) {
        return Long.parseLong(etag.replace("\"", ""));
    }

    private static Response patch(String path, String etag, String field, String value) {
        return given().header("Idempotency-Key", value).header("If-Match", etag)
            .contentType(ContentType.JSON).body(Map.of(field, value)).patch(path);
    }
}
