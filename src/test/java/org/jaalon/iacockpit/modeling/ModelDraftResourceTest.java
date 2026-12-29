package org.jaalon.iacockpit.modeling;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.quarkus.test.junit.QuarkusTest;
import io.restassured.response.Response;
import jakarta.inject.Inject;
import jakarta.persistence.EntityManager;
import io.quarkus.test.InjectMock;
import io.quarkus.test.junit.mockito.InjectSpy;
import jakarta.transaction.Transactional;
import org.jaalon.iacockpit.audit.AuditService;
import org.jaalon.iacockpit.core.contract.ResourceId;
import org.jaalon.iacockpit.core.identity.Actor;
import org.jaalon.iacockpit.core.identity.ActorProvider;
import org.jaalon.iacockpit.gateway.ReplayAssertions;
import org.jaalon.iacockpit.gateway.policy.Access;
import org.jaalon.iacockpit.gateway.policy.AuthorizationService;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.util.HashSet;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

import static io.restassured.RestAssured.given;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

@QuarkusTest
class ModelDraftResourceTest {
    @Inject
    EntityManager db;

    @Inject
    ObjectMapper mapper;

    @InjectMock
    ActorProvider actors;

    @InjectSpy
    AuthorizationService authorization;

    @InjectSpy
    AuditService audit;

    ReplayAssertions access;

    @BeforeEach
    void configureActor() {
        var owner = new Actor("local-admin", "Local");
        when(actors.getCurrentActor()).thenReturn(owner);
        access = new ReplayAssertions(db, actors, authorization, owner, new Actor("other", "Other"));
    }

    @AfterEach
    @Transactional
    void removeDraftFixturesBeforeProjectTeardown() {
        db.createNativeQuery("delete from model_drafts").executeUpdate();
    }

    private String snapshot() {
        return access.snapshot() + db.createNativeQuery("""
            select cast(jsonb_agg(to_jsonb(d) order by id) as text) from model_drafts d
            """).getSingleResult();
    }

    private String project() {
        return "/api/v1/projects/" + given().contentType("application/json")
            .header("Idempotency-Key", UUID.randomUUID().toString()).body("{\"name\":\"Studio\"}")
            .post("/api/v1/projects").then().statusCode(201).extract().path("id");
    }

    private String definition() {
        return """
            {"name":"Inventory","types":[
              {"name":"Piece-%s","properties":[
                {"name":"Title","kind":"text","required":true},
                {"name":"Weight","kind":"number","required":false}]},
              {"name":"Loan-%s","properties":[
                {"name":"Starts","kind":"date","required":true},
                {"name":"Stage","kind":"choice","required":false,"options":["New","Closed"]}]}]}
            """.formatted(UUID.randomUUID(), UUID.randomUUID());
    }

    private Response post(String collection, String key, String body) {
        return given().contentType("application/json").header("Idempotency-Key", key).body(body).post(collection);
    }

    @Test
    void persistsNewTypesOnceAndKeepsProjectsIsolated() throws Exception {
        String project = project();
        String collection = project + "/model-drafts";
        String request = definition();
        String key = UUID.randomUUID().toString();
        String projectId = project.substring(project.lastIndexOf('/') + 1);
        String action = "/api/v1/actions/" + given().contentType("application/json")
            .header("Idempotency-Key", UUID.randomUUID().toString()).body(java.util.Map.of(
                "title", "Unchanged", "primaryProjectId", projectId))
            .post("/api/v1/actions").then().statusCode(201).extract().path("id");
        String active = given().get(action).then().statusCode(200).extract().asString();
        String before = given().get(project).then().statusCode(200).extract().asString();
        var created = post(collection, key, request).then().statusCode(201).extract();
        var draft = mapper.readTree(created.asString());
        assertEquals(projectId, draft.get("projectId").asText());
        var expected = mapper.readTree(request);
        assertEquals(expected.get("name"), draft.get("name"));
        assertEquals(2, draft.get("types").size());
        var ids = new HashSet<UUID>();
        assertTrue(ids.add(UUID.fromString(draft.get("id").asText())));
        for (int i = 0; i < 2; i++) {
            var type = draft.get("types").get(i);
            var original = expected.get("types").get(i);
            assertEquals(original.get("name"), type.get("name"));
            assertTrue(ids.add(UUID.fromString(type.get("id").asText())));
            assertEquals(2, type.get("properties").size());
            for (int j = 0; j < 2; j++) {
                var property = type.get("properties").get(j);
                assertTrue(ids.add(UUID.fromString(property.get("id").asText())));
                for (String field : List.of("name", "kind", "required", "options")) {
                    assertEquals(original.get("properties").get(j).get(field), property.get(field));
                }
            }
        }
        String path = collection + "/" + draft.get("id").asText();
        assertTrue(created.header("Location").endsWith(path));
        var read = given().get(path).then().statusCode(200).extract();
        assertEquals("\"0\"", read.header("ETag"));
        assertEquals(read.header("ETag"), created.header("ETag"));
        assertEquals(draft, mapper.readTree(read.asString()));
        given().get(project() + "/model-drafts/" + draft.get("id").asText()).then().statusCode(404);
        String stored = (String) db.createNativeQuery("""
            select cast(document as text) from model_drafts where project_id = ?1
            """).setParameter(1, UUID.fromString(projectId)).getSingleResult();
        assertEquals(draft, mapper.readTree(stored));
        assertEquals(1L, db.createNativeQuery("""
            select count(*) from model_drafts d
            join audit_log a on a.xmin = d.xmin and a.resource = ?2 and a.action = 'CREATE'
            join mutation_events e on e.xmin = d.xmin and e.resource_id = d.id and e.revision = 0
            join idempotency_keys k on k.xmin = d.xmin and k.key = ?3
            where d.project_id = ?1 and e.resource_kind = 'MODEL_DRAFT' and e.operation = 'CREATE'
            """).setParameter(1, UUID.fromString(projectId)).setParameter(2, "model-draft/" + draft.get("id").asText())
            .setParameter(3, key).getSingleResult());
        var after = snapshot();
        var replay = post(collection, key, request).then().statusCode(201).extract();
        assertEquals(created.header("Location"), replay.header("Location"));
        assertEquals(created.header("ETag"), replay.header("ETag"));
        assertEquals(draft, mapper.readTree(replay.asString()));
        post(collection, key, definition()).then().statusCode(409);
        assertEquals(after, snapshot());
        assertEquals(active, given().get(action).then().statusCode(200).extract().asString());
        assertEquals(before, given().get(project).then().statusCode(200).extract().asString());
    }

    @Test
    void invalidPropertiesAreLocatedWithoutReservingTheKeyOrEchoingInput() {
        String collection = project() + "/model-drafts";
        String key = UUID.randomUUID().toString();
        var before = snapshot();
        String request = definition();
        String marker = "synthetic-private-draft";
        var invalid = request.replace("Weight", " title ").replace("Inventory", marker)
            .replace("\"number\"", "\"number\",\"options\":[\"unexpected\"]");
        var response = post(collection, key, invalid).then().statusCode(400)
            .contentType("application/problem+json").extract();
        assertEquals(List.of("types[0].properties[1].name", "types[0].properties[1].options"),
            response.jsonPath().getList("errors.path"));
        assertFalse(response.asString().contains(marker));
        given().contentType("application/json").body(request).post(collection).then().statusCode(400);
        assertEquals(before, snapshot());
        post(collection, key, request.replace("Inventory", marker)).then().statusCode(201);
        assertEquals(0L, db.createNativeQuery("select count(*) from audit_log where details like ?1")
            .setParameter(1, "%" + marker + "%").getSingleResult());
    }

    @Test
    void rechecksDraftAndProjectPermissionsEvenForReplays() {
        String collection = project() + "/model-drafts";
        String key = UUID.randomUUID().toString();
        String request = definition();
        String before = snapshot();
        access.checkProjectAccess(() -> post(collection, key, request));
        assertEquals(before, snapshot());
        String id = post(collection, key, request).then().statusCode(201).extract().path("id");
        String path = collection + "/" + id;
        String after = snapshot();
        access.check(() -> post(collection, key, request), "model_draft", "create", 201);
        access.check(() -> given().get(path), "model_draft", "read", 200);
        access.checkReadAccess(() -> post(collection, key, request), "model_draft");
        access.checkProjectAccess(() -> post(collection, key, request));
        access.checkProjectAccess(() -> given().get(path));
        assertEquals(after, snapshot());
    }

    @Test
    void isolatesDraftsWhenOnlyOneProjectBecomesInaccessibleToTheOwner() throws Exception {
        String projectA = project();
        String projectB = project();
        String collectionA = projectA + "/model-drafts";
        String collectionB = projectB + "/model-drafts";
        String keyB = UUID.randomUUID().toString();
        String requestB = definition();
        var createdB = post(collectionB, keyB, requestB).then().statusCode(201).extract();
        String draftB = createdB.path("id");
        UUID idB = UUID.fromString(projectB.substring(projectB.lastIndexOf('/') + 1));
        var deniedProject = new Access.Item(new ResourceId(ResourceId.Kind.PROJECT, idB));
        String before;
        try {
            doReturn(false).when(authorization).isAuthorized(access.owner(), deniedProject, "read");
            var createdA = post(collectionA, UUID.randomUUID().toString(), definition())
                .then().statusCode(201).extract();
            assertEquals(projectA, "/api/v1/projects/" + createdA.path("projectId"));
            var readA = given().get(collectionA + "/" + createdA.path("id")).then().statusCode(200).extract();
            assertEquals(mapper.readTree(createdA.asString()), mapper.readTree(readA.asString()));

            before = snapshot();
            assertDraftForbidden(given().get(collectionB + "/" + draftB), draftB);
            assertDraftForbidden(post(collectionB, UUID.randomUUID().toString(), definition()), draftB);
            assertDraftForbidden(post(collectionB, keyB, requestB), draftB);
            assertEquals(before, snapshot());
        } finally {
            reset(authorization);
        }

        var replay = post(collectionB, keyB, requestB).then().statusCode(201).extract();
        assertEquals(createdB.header("Location"), replay.header("Location"));
        assertEquals(createdB.header("ETag"), replay.header("ETag"));
        assertEquals(mapper.readTree(createdB.asString()), mapper.readTree(replay.asString()));
        assertEquals(before, snapshot());
    }

    private static void assertDraftForbidden(Response response, String draftId) {
        assertEquals(403, response.statusCode());
        assertNull(response.header("ETag"));
        assertNull(response.header("Location"));
        assertTrue(response.contentType().startsWith("application/problem+json"));
        assertTrue(List.of("type", "title", "detail", "status", "instance")
            .containsAll(response.jsonPath().<String, Object>getMap("$").keySet()));
        for (String marker : List.of(draftId, "Inventory", "Piece-", "Loan-", "Weight", "Closed")) {
            assertFalse(response.asString().contains(marker));
        }
    }

    @Test
    void interruptedCreationRollsBackAndCanBeRetried() {
        String collection = project() + "/model-drafts";
        String key = UUID.randomUUID().toString();
        String request = definition();
        String before = snapshot();
        doThrow(new jakarta.ws.rs.ServiceUnavailableException()).when(audit).recordEvent(any(), anyLong(), anyString());
        post(collection, key, request).then().statusCode(503);
        assertEquals(before, snapshot());
        reset(audit);
        doThrow(new IllegalStateException()).when(authorization).isAuthorized(any(), any(), anyString());
        post(collection, key, request).then().statusCode(503);
        assertEquals(before, snapshot());
        reset(authorization);
        post(collection, key, request).then().statusCode(201);
    }

    @Test
    void competingPayloadsCannotOverwriteTheWinner() throws Exception {
        String collection = project() + "/model-drafts";
        String key = UUID.randomUUID().toString();
        var barrier = new CyclicBarrier(2);
        var requests = List.of(definition(), definition());
        try (var pool = Executors.newFixedThreadPool(2)) {
            var calls = requests.stream().map(request -> pool.submit(() -> {
                barrier.await(10, TimeUnit.SECONDS);
                return post(collection, key, request);
            })).toList();
            var first = calls.getFirst().get(15, TimeUnit.SECONDS);
            var second = calls.getLast().get(15, TimeUnit.SECONDS);
            assertEquals(List.of(201, 409), java.util.stream.Stream.of(first, second)
                .map(Response::statusCode).sorted().toList());
            var winner = first.statusCode() == 201 ? first : second;
            assertEquals(winner.asString(), post(collection, key,
                requests.get(first.statusCode() == 201 ? 0 : 1)).then().statusCode(201).extract().asString());
        }
    }

    @Test
    void contractExposesBothOperationsAndIndexedErrors() throws Exception {
        var schema = mapper.readTree(given().get("/q/openapi?format=json")
            .then().statusCode(200).extract().asString());
        String path = "/api/v1/projects/{projectId}/model-drafts";
        var create = schema.required("paths").required(path).required("post");
        assertEquals("#/components/schemas/ModelDraftRequest",
            create.at("/requestBody/content/application~1json/schema/$ref").asText());
        create.at("/responses/201/headers").required("Location");
        create.at("/responses/201/headers").required("ETag");
        create.required("responses").required("409");
        var read = schema.required("paths").required(path + "/{draftId}").required("get");
        assertEquals("#/components/schemas/ModelDraft",
            read.at("/responses/200/content/application~1json/schema/$ref").asText());
        assertEquals("#/components/schemas/FieldError",
            schema.at("/components/schemas/InputProblem/properties/errors/items/$ref").asText());
        assertEquals(List.of("text", "number", "date", "choice"),
            schema.at("/components/schemas/PropertyKind/enum").valueStream().map(n -> n.asText()).toList());
    }
}
