package org.jaalon.iacockpit.gateway;

import org.jaalon.iacockpit.gateway.policy.Access;
import org.jaalon.iacockpit.gateway.policy.AuthorizationService;
import io.restassured.response.Response;
import jakarta.persistence.EntityManager;
import org.jaalon.iacockpit.core.identity.Actor;
import org.jaalon.iacockpit.core.identity.ActorProvider;

import java.util.List;
import java.util.function.Supplier;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

public record ReplayAssertions(EntityManager db, ActorProvider provider, AuthorizationService authorization,
                               Actor owner, Actor other) {
    public void check(Supplier<Response> command, String resource, String operation, int success) {
        var before = snapshot();
        when(provider.getCurrentActor()).thenReturn(other);
        deny(command.get(), 403);
        // Even a general permission cannot override ownership.
        doReturn(true).when(authorization).isAuthorized(eq(other), any(), anyString());
        deny(command.get(), 404);
        when(provider.getCurrentActor()).thenReturn(owner);
        doReturn(false).when(authorization).isAuthorized(eq(owner), target(resource), eq(operation));
        deny(command.get(), 403);
        reset(authorization);
        command.get().then().statusCode(success);
        assertEquals(before, snapshot());
    }

    public void checkProjectAccess(Supplier<Response> command) {
        checkReadAccess(command, "project");
    }

    public void checkReadAccess(Supplier<Response> command, String resource) {
        var before = snapshot();
        doReturn(false).when(authorization).isAuthorized(eq(owner), target(resource), eq("read"));
        try {
            deny(command.get(), 403);
        } finally {
            reset(authorization);
        }
        assertEquals(before, snapshot());
    }

    private static Access target(String resource) {
        return argThat(access -> access != null && access.kind().name().equalsIgnoreCase(resource));
    }

    private void deny(Response response, int status) {
        assertEquals(status, response.statusCode());
        assertNull(response.header("ETag"));
        assertNull(response.header("Location"));
        if (status == 403) {
            assertTrue(response.contentType().startsWith("application/problem+json"));
            assertTrue(List.of("type", "title", "detail", "status", "instance")
                .containsAll(response.jsonPath().<String, Object>getMap("$").keySet()));
        } else {
            assertEquals("", response.asString());
        }
    }

    private String snapshot() {
        return (String) db.createNativeQuery("""
            select cast(jsonb_build_array(
                (select jsonb_agg(to_jsonb(t) order by to_jsonb(t)) from projects t),
                (select jsonb_agg(to_jsonb(t) order by to_jsonb(t)) from actions t),
                (select jsonb_agg(to_jsonb(t) order by to_jsonb(t)) from action_planning t),
                (select jsonb_agg(to_jsonb(t) order by to_jsonb(t)) from action_project_links t),
                (select jsonb_agg(to_jsonb(t) order by to_jsonb(t)) from audit_log t),
                (select jsonb_agg(to_jsonb(t) order by to_jsonb(t)) from mutation_events t),
                (select jsonb_agg(to_jsonb(t) order by to_jsonb(t)) from idempotency_keys t)
            ) as text)
            """).getSingleResult();
    }
}
