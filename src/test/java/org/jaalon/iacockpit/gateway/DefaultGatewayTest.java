package org.jaalon.iacockpit.gateway;

import io.quarkus.test.InjectMock;
import io.quarkus.test.junit.QuarkusTest;
import io.restassured.http.ContentType;
import io.restassured.response.Response;
import jakarta.inject.Inject;
import jakarta.persistence.EntityManager;
import org.eclipse.microprofile.config.inject.ConfigProperty;
import org.jaalon.iacockpit.core.exception.UnauthorizedException;
import org.jaalon.iacockpit.core.identity.Actor;
import org.jaalon.iacockpit.core.identity.ActorProvider;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import java.util.Map;
import java.util.UUID;
import java.util.function.Supplier;

import static io.restassured.RestAssured.given;
import static org.hamcrest.CoreMatchers.containsString;
import static org.hamcrest.CoreMatchers.is;
import static org.hamcrest.CoreMatchers.not;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.Mockito.when;

@QuarkusTest
public class DefaultGatewayTest {

    private static final Actor OTHER = new Actor("unknown", "Unknown");

    @InjectMock
    ActorProvider actorProvider;

    @Inject
    SecurityGateway gateway;

    @Inject
    EntityManager db;

    @ConfigProperty(name = "iacockpit.local-actor.id", defaultValue = "local-admin")
    String localActorId;

    @ParameterizedTest
    @CsvSource({
        "project,read,true", "project,create,true", "project,update,true",
        "action,read,true", "action,create,true", "action,update,true",
        "model-draft,read,true", "model-draft,create,true", "model-draft,update,false",
        "model-draft,link,false", "model-draft,unlink,false",
        "action,link,true", "action,unlink,true",
        "project,link,false", "project,unlink,false", "unknown,read,false", "action,udpate,false",
        "action,Update,false", "action,,false", ",read,false"
    })
    void onlyExplicitPermissionsAreGranted(String resource, String operation, boolean allowed) {
        when(actorProvider.getCurrentActor()).thenReturn(OTHER);
        assertThrows(UnauthorizedException.class, () -> authorize(resource, operation));

        when(actorProvider.getCurrentActor()).thenReturn(new Actor(localActorId, "Local"));
        if (allowed) {
            authorize(resource, operation);
        } else {
            assertThrows(UnauthorizedException.class, () -> authorize(resource, operation));
        }
    }

    private void authorize(String resource, String operation) {
        if ("create".equals(operation)) {
            gateway.collection(resource + "s", operation);
        } else {
            String alias = "action".equals(resource) && ("link".equals(operation) || "unlink".equals(operation))
                ? "project-links" : resource;
            gateway.item(alias, UUID.randomUUID(), operation);
        }
    }

    @Test
    void replayRequiresCurrentPermissionAndNeverWritesTwice() {
        var local = new Actor(localActorId, "Local");
        when(actorProvider.getCurrentActor()).thenReturn(local);
        String key = UUID.randomUUID().toString();
        String projects = "/api/v1/projects";
        Response project = checkReplay(local, 201, () -> given().header("Idempotency-Key", key + "-project")
            .contentType(ContentType.JSON).body(Map.of("name", "Private project")).post(projects));
        String projectId = project.path("id");
        checkReplay(local, 200, () -> given().header("Idempotency-Key", key + "-rename")
            .header("If-Match", project.header("ETag")).contentType(ContentType.JSON)
            .body(Map.of("name", "Private revision")).patch(projects + "/" + projectId));

        String actions = "/api/v1/actions";
        Response created = checkReplay(local, 201, () -> given().header("Idempotency-Key", key + "-action")
            .contentType(ContentType.JSON).body(Map.of("title", "Private action")).post(actions));
        String action = actions + "/" + created.path("id");
        Response updated = checkReplay(local, 200, () -> given().header("Idempotency-Key", key + "-edit")
            .header("If-Match", created.header("ETag")).contentType(ContentType.JSON)
            .body(Map.of("title", "Private change")).patch(action));
        String links = action + "/project-links";
        Response linked = checkReplay(local, 204, () -> given().header("Idempotency-Key", key + "-link")
            .header("If-Match", updated.header("ETag")).contentType(ContentType.JSON)
            .body(Map.of("projectId", projectId)).post(links));
        checkReplay(local, 204, () -> given().header("Idempotency-Key", key + "-unlink")
            .header("If-Match", linked.header("ETag")).delete(links + "/" + projectId));
    }

    private Response checkReplay(Actor local, int status, Supplier<Response> command) {
        Response initial = command.get();
        assertEquals(status, initial.statusCode());
        String before = snapshot();
        when(actorProvider.getCurrentActor()).thenReturn(OTHER);
        Response denied = command.get();
        denied.then().statusCode(403).contentType("application/problem+json")
            .body("status", is(403))
            .body(not(containsString("Private")));
        assertNull(denied.header("ETag"));
        assertNull(denied.header("Location"));
        assertEquals(before, snapshot());

        when(actorProvider.getCurrentActor()).thenReturn(local);
        Response replay = command.get();
        assertEquals(status, replay.statusCode());
        assertEquals(initial.asString(), replay.asString());
        assertEquals(initial.header("ETag"), replay.header("ETag"));
        assertEquals(initial.header("Location"), replay.header("Location"));
        assertEquals(before, snapshot());
        return initial;
    }

    private String snapshot() {
        return (String) db.createNativeQuery("""
            select cast(jsonb_build_array(
                (select jsonb_agg(to_jsonb(t) order by to_jsonb(t)) from projects t),
                (select jsonb_agg(to_jsonb(t) order by to_jsonb(t)) from actions t),
                (select jsonb_agg(to_jsonb(t) order by to_jsonb(t)) from action_planning t),
                (select jsonb_agg(to_jsonb(t) order by to_jsonb(t)) from action_project_links t),
                (select jsonb_agg(to_jsonb(t) order by to_jsonb(t)) from audit_log t),
                (select jsonb_agg(to_jsonb(t) order by to_jsonb(t)) from idempotency_keys t)
            ) as text)
            """).getSingleResult();
    }

    @Test
    public void testGatewayDeniesByDefault() {
        when(actorProvider.getCurrentActor()).thenReturn(OTHER);

        given()
          .when().get("/test/gateway")
          .then()
             .statusCode(403)
             .contentType("application/problem+json")
             .body("detail", containsString("is not authorized"));
    }
}
