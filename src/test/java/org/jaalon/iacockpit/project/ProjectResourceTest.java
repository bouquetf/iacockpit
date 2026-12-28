package org.jaalon.iacockpit.project;

import org.jaalon.iacockpit.InputValidationAssertions;
import org.jaalon.iacockpit.core.contract.ProjectRef;
import org.jaalon.iacockpit.core.contract.ProjectReferences;
import org.jaalon.iacockpit.core.contract.Revision;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.jaalon.iacockpit.ConcurrentPatchAssertions;
import org.jaalon.iacockpit.audit.AuditService;
import io.quarkus.test.InjectMock;
import io.quarkus.test.junit.mockito.InjectSpy;
import io.restassured.response.Response;
import org.jaalon.iacockpit.core.contract.ResourceId.Kind;
import org.jaalon.iacockpit.gateway.policy.AuthorizationService;
import org.jaalon.iacockpit.gateway.ReplayAssertions;
import java.util.function.Supplier;
import io.quarkus.test.junit.QuarkusTest;
import io.restassured.http.ContentType;
import jakarta.inject.Inject;
import jakarta.persistence.EntityManager;
import org.jaalon.iacockpit.core.identity.Actor;
import org.jaalon.iacockpit.core.identity.ActorProvider;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.Mockito;

import java.util.UUID;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

import static io.restassured.RestAssured.given;
import static org.hamcrest.CoreMatchers.*;
import static org.junit.jupiter.api.Assertions.assertEquals;

@QuarkusTest
public class ProjectResourceTest {

    @ParameterizedTest
    @CsvSource({"false,key", "true,key", "false,name", "true,name", "false,missing", "false,blank", "true,blank"})
    void inputLimits(boolean patch, String invalid) {
        InputValidationAssertions.check(entityManager, "Project", "name", patch, invalid);
    }

    @InjectSpy
    AuditService audit;

    @InjectMock
    ProfileCatalog catalog;

    @Test
    void workflowSelectionUsesProjectPermissionsAndAtomicReplay() throws Exception {
        String collection = "/api/v1/projects";
        var access = new ReplayAssertions(entityManager, actorProvider, authorization, ADMIN_ACTOR, USER_ACTOR);
        var created = given().contentType(ContentType.JSON).header("Idempotency-Key", "old-project")
            .body(new ProjectCreateRequest("Existing", null)).post(collection).then().statusCode(201)
            .body("profile", nullValue()).extract();
        UUID id = UUID.fromString(created.path("id"));
        String path = collection + "/" + id;
        given().get(path).then().statusCode(200).header("ETag", "\"0\"")
            .body("profile", nullValue()).body("createdAt", instanceOf(String.class));
        String invalid = "3".repeat(40);
        Mockito.when(catalog.require(invalid, id)).thenThrow(new jakarta.ws.rs.BadRequestException());
        var before = access.snapshot();
        given().header("Idempotency-Key", "bad").header("If-Match", created.header("ETag"))
            .contentType(ContentType.JSON).body(new ProjectPatchRequest("Rejected", null, null, invalid))
            .patch(path).then().statusCode(400);
        assertEquals(before, access.snapshot());
        access.checkProjectAccess(() -> given().queryParam("projectId", id).get(collection + "/profiles"));
        Mockito.verify(catalog, Mockito.never()).list(id);

        ProjectProfile.Manifest definition;
        try (var stream = getClass().getResourceAsStream("/profile.yaml")) {
            definition = ProfileManifest.parse(stream.readAllBytes());
        }
        String first = "1".repeat(40);
        String second = "2".repeat(40);
        Mockito.when(catalog.require(first, id)).thenReturn(new ProjectProfile(first, definition));
        Mockito.when(catalog.require(second, id)).thenReturn(new ProjectProfile(second, definition));
        var winner = ConcurrentPatchAssertions.race(audit, "project/" + id,
            () -> selectWorkflow(path, first), () -> selectWorkflow(path, second));
        String selected = winner.firstWon() ? first : second;
        winner.response().then().body("profile.revision", is(selected)).body("revision", is(1));
        var stored = given().get(path).then().statusCode(200).header("ETag", "\"1\"")
            .body("revision", is(1)).body("profile.revision", is(selected))
            .body("profile.manifest.proposer.id", is("model-designer"))
            .body("profile.manifest.verifier.id", is("model-reviewer")).extract();
        assertEquals(new ProjectProfile(selected, definition), stored.jsonPath().getObject("profile", ProjectProfile.class));
        Mockito.reset(catalog);
        var snapshot = access.snapshot();
        selectWorkflow(path, selected).then().statusCode(200).header("ETag", "\"1\"")
            .body(is(winner.response().asString()));
        Mockito.verifyNoInteractions(catalog);
        // PostgreSQL records the writing transaction in xmin for each new row version.
        assertEquals(1L, entityManager.createNativeQuery("""
            select count(*) from projects p
            join audit_log a on a.xmin = p.xmin and a.resource = ?2 and a.action = 'UPDATE'
            join mutation_events e on e.xmin = p.xmin and e.resource_id = p.id and e.revision = p.revision
            join idempotency_keys k on k.xmin = p.xmin and k.key = ?3
            where p.id = ?1 and e.resource_kind = 'PROJECT' and e.operation = 'UPDATE'
            """).setParameter(1, id).setParameter(2, "project/" + id).setParameter(3, selected).getSingleResult());
        assertEquals(snapshot, access.snapshot());
        assertEquals(1L, entityManager.createQuery("select count(a) from AuditLog a where a.action = 'UPDATE'")
            .getSingleResult());
    }

    private Response selectWorkflow(String path, String revision) {
        return given().header("Idempotency-Key", revision).header("If-Match", "\"0\"")
            .contentType(ContentType.JSON).body(new ProjectPatchRequest(null, null, null, revision)).patch(path);
    }

    @Test
    void concurrentPatchesCommitOnlyOneUpdate() throws Exception {
        ConcurrentPatchAssertions.check(audit, entityManager, "project", "name");
    }

    @InjectSpy
    AuthorizationService authorization;

    @Test
    void concurrentRequestsShareOneCreation() throws Exception {
        var barrier = new CyclicBarrier(2);
        try (var pool = Executors.newFixedThreadPool(2)) {
            java.util.concurrent.Callable<Response> create = () -> {
                barrier.await(10, TimeUnit.SECONDS);
                return given().header("Idempotency-Key", "race").contentType(ContentType.JSON)
                    .body(new ProjectCreateRequest("Aa", null)).post("/api/v1/projects");
            };
            var first = pool.submit(create);
            var second = pool.submit(create);
            var result = first.get(20, TimeUnit.SECONDS).then().statusCode(201).extract();
            second.get(20, TimeUnit.SECONDS).then().statusCode(201)
                .header("Location", result.header("Location")).header("ETag", result.header("ETag"))
                .body(is(result.asString()));
        }
        // "Aa" and "BB" collide under the old String.hashCode().
        given().header("Idempotency-Key", "race").contentType(ContentType.JSON)
            .body(new ProjectCreateRequest("BB", null)).post("/api/v1/projects").then().statusCode(409);
        assertEquals(1L, entityManager.createQuery("select count(k) from IdempotencyKey k").getSingleResult());
        assertEquals(1L, entityManager.createQuery("select count(p) from Project p").getSingleResult());
        assertEquals(1L, entityManager.createQuery("select count(a) from AuditLog a").getSingleResult());
    }

    @Test
    void historicalCreationWithActorKeepsItsStoredBody() {
        var request = new ProjectCreateRequest("Original", null);
        Supplier<Response> create = historicalCreation(request);
        var initial = create.get().then().statusCode(201).extract();
        io.quarkus.narayana.jta.QuarkusTransaction.requiringNew().run(() ->
            entityManager.createNativeQuery("""
                update idempotency_keys set request_hash = :hash, response_headers = null where key = 'old'
                """).setParameter("hash", String.valueOf(request.toString().hashCode())).executeUpdate());
        given().header("Idempotency-Key", "edit").header("If-Match", initial.header("ETag"))
            .contentType(ContentType.JSON).body(new ProjectPatchRequest("Renamed", null, null))
            .patch("/api/v1/projects/" + initial.path("id")).then().statusCode(200);
        create.get().then().statusCode(201).header("Location", initial.header("Location"))
            .header("ETag", initial.header("ETag")).body(is(initial.asString()));
        assertEquals(2L, entityManager.createQuery("select count(a) from AuditLog a").getSingleResult());
    }

    @Test
    void historicalKeyWithoutActorRemainsReserved() {
        io.quarkus.narayana.jta.QuarkusTransaction.requiringNew().run(() ->
            entityManager.createNativeQuery("""
                insert into idempotency_keys (key, method, path, response_status)
                values ('legacy', 'POST', '/api/v1/projects', 201)
                """).executeUpdate());
        given().header("Idempotency-Key", "legacy").contentType(ContentType.JSON)
            .body(new ProjectCreateRequest("Private", null)).post("/api/v1/projects")
            .then().statusCode(404).body(is(""));
        assertEquals(1L, entityManager.createQuery("select count(k) from IdempotencyKey k").getSingleResult());
        assertEquals(0L, entityManager.createQuery("select count(p) from Project p").getSingleResult());
        assertEquals(0L, entityManager.createQuery("select count(a) from AuditLog a").getSingleResult());
    }

    @Test
    void projectReadsRequirePermissionEvenForOwner() {
        var access = new ReplayAssertions(entityManager, actorProvider, authorization, ADMIN_ACTOR, USER_ACTOR);
        String path = "/api/v1/projects";
        String id = given().header("Idempotency-Key", "private").contentType(ContentType.JSON)
            .body(new ProjectCreateRequest("Private", null)).post(path)
            .then().statusCode(201).extract().path("id");
        org.junit.jupiter.api.Assertions.assertAll(
            () -> access.checkProjectAccess(() -> given().get(path)),
            () -> access.checkProjectAccess(() -> given().get(path + "/" + id)));
    }

    @Test
    void projectReplayChecksCurrentPermissions() {
        var replay = new ReplayAssertions(entityManager, actorProvider, authorization, ADMIN_ACTOR, USER_ACTOR);
        String path = "/api/v1/projects";
        Supplier<Response> create = () -> given().header("Idempotency-Key", "create")
            .contentType(ContentType.JSON).body(new ProjectCreateRequest("Private", null)).post(path);
        var created = create.get().then().statusCode(201).extract();
        replay.check(create, "project", "create", 201);
        replay.checkProjectAccess(create);

        Supplier<Response> patch = () -> given().header("Idempotency-Key", "patch")
            .header("If-Match", created.header("ETag")).contentType(ContentType.JSON)
            .body(new ProjectPatchRequest("Changed", null, null)).patch(path + "/" + created.path("id"));
        var updated = patch.get().then().statusCode(200).extract();
        replay.check(patch, "project", "update", 200);
        replay.checkProjectAccess(patch);
        given().header("Idempotency-Key", "later").header("If-Match", updated.header("ETag"))
            .contentType(ContentType.JSON).body(new ProjectPatchRequest("Later", null, null))
            .patch(path + "/" + created.path("id")).then().statusCode(200);
        create.get().then().statusCode(201).header("Location", created.header("Location"))
            .header("ETag", created.header("ETag")).body(is(created.asString()));
        patch.get().then().statusCode(200).header("ETag", updated.header("ETag")).body(is(updated.asString()));
        assertEquals(3L, entityManager.createQuery("select count(a) from AuditLog a").getSingleResult());
    }

    @InjectMock
    ActorProvider actorProvider;

    @Inject
    EntityManager entityManager;

    private static final String ADMIN_ID = "local-admin";
    private static final Actor ADMIN_ACTOR = new Actor(ADMIN_ID, "Admin");
    private static final String USER_ID = "other-user";
    private static final Actor USER_ACTOR = new Actor(USER_ID, "User");

    @BeforeEach
    @jakarta.transaction.Transactional
    void setup() {
        Mockito.when(actorProvider.getCurrentActor()).thenReturn(ADMIN_ACTOR);
        entityManager.createQuery("DELETE FROM Action").executeUpdate();
        entityManager.createQuery("DELETE FROM IdempotencyKey").executeUpdate();
        entityManager.createQuery("DELETE FROM Project").executeUpdate();
        entityManager.createQuery("DELETE FROM AuditLog").executeUpdate();
    }

    @Test
    void closedProjectRejectsReopeningAtomically() {
        InputValidationAssertions.checkTerminalState(entityManager, "Project", "name", "status", "CLOSED", "ACTIVE");
    }

    @Inject
    com.fasterxml.jackson.databind.ObjectMapper mapper;

    @Test
    void projectResponseContracts() throws Exception {
        String path = "/api/v1/projects";
        var schema = mapper.readTree(given().get("/q/openapi?format=json")
            .then().statusCode(200).extract().asString());
        InputValidationAssertions.assertProblemContract(schema, path);
        var paths = schema.required("paths");
        var actions = paths.required(path + "/{projectId}/actions").required("get");
        assertEquals("apiV1ProjectsProjectIdActionsGet", actions.required("operationId").asText());
        assertEquals("Project Resource", actions.at("/tags/0").asText());
        var post = paths.required(path).at("/post/responses");
        var detail = paths.required(path + "/{id}");
        InputValidationAssertions.assertIfMatch(detail.required("patch"));
        org.junit.jupiter.api.Assertions.assertFalse(post.has("200"));
        assertEquals("string", post.at("/201/headers/Location/schema/type").asText());
        for (var response : java.util.List.of(post.required("201"), detail.at("/get/responses/200"),
                detail.at("/patch/responses/200"))) {
            assertEquals("#/components/schemas/ProjectDTO", response.at("/content/application~1json/schema/$ref").asText());
            assertEquals("string", response.at("/headers/ETag/schema/type").asText());
        }
        var properties = schema.at("/components/schemas/ProjectDTO/properties");
        assertEquals("#/components/schemas/UUID", properties.at("/id/$ref").asText());
        assertEquals("uuid", schema.at("/components/schemas/UUID/format").asText());
        assertEquals("integer", properties.at("/revision/type").asText());

        Response created = given().contentType(ContentType.JSON).header("Idempotency-Key", "create")
            .body(java.util.Map.of("name", "original")).post(path).then().statusCode(201)
            .contentType(ContentType.JSON).header("ETag", "\"0\"").body("revision", is(0))
            .body("name", is("original")).extract().response();
        String id = UUID.fromString(created.jsonPath().getString("id")).toString();
        String url = created.header("Location");
        assertEquals(path + "/" + id, java.net.URI.create(url).getPath());
        given().get(url).then().statusCode(200).contentType(ContentType.JSON)
            .header("ETag", created.header("ETag")).body("id", is(id))
            .body("name", is("original")).body("revision", is(0));
        given().contentType(ContentType.JSON).header("Idempotency-Key", "edit")
            .header("If-Match", created.header("ETag")).body(java.util.Map.of("name", "edited"))
            .patch(url).then().statusCode(200).contentType(ContentType.JSON).header("ETag", "\"1\"")
            .body("id", is(id)).body("name", is("edited")).body("revision", is(1));
    }

    @Inject
    ProjectReferences references;

    private ProjectRef readReference(UUID id) {
        // Each HTTP mutation commits outside the test's persistence context.
        return io.quarkus.narayana.jta.QuarkusTransaction.requiringNew().call(() -> references.requireAccessible(id));
    }

    @Test
    void historicalProjectsKeepTheirReferencesAndLinksAcrossTransitions() {
        var primary = UUID.randomUUID();
        var secondary = UUID.randomUUID();
        var action = UUID.randomUUID();
        io.quarkus.narayana.jta.QuarkusTransaction.requiringNew().run(() -> {
            entityManager.createNativeQuery("""
                insert into projects (id, name, status, revision, owner_id)
                values (?1, 'Primary', 'ACTIVE', 4, 'local-admin'),
                       (?2, 'Secondary', 'INCUBATION', 7, 'local-admin')
                """).setParameter(1, primary).setParameter(2, secondary).executeUpdate();
            entityManager.createNativeQuery("""
                insert into actions (id, title, state, revision, owner_id, primary_project_id)
                values (?1, 'Historic', 'OPEN', 5, 'local-admin', ?2)
                """).setParameter(1, action).setParameter(2, primary).executeUpdate();
            entityManager.createNativeQuery("""
                insert into action_project_links (action_id, project_id) values (?1, ?2)
                """).setParameter(1, action).setParameter(2, secondary).executeUpdate();
        });
        String path = "/api/v1/projects/" + secondary;
        int revision = 7;
        assertEquals(new ProjectRef(secondary, new Revision(revision)), readReference(secondary));
        for (String status : java.util.List.of("ACTIVE", "PAUSED", "ACTIVE", "CLOSED")) {
            given().contentType(ContentType.JSON).header("Idempotency-Key", "status-" + revision)
                .header("If-Match", "\"" + revision + "\"").body(java.util.Map.of("status", status))
                .patch(path).then().statusCode(200).body("status", is(status)).body("ownerId", is(ADMIN_ID))
                .body("id", is(secondary.toString())).body("revision", is(revision + 1));
            revision++;
            assertEquals(new ProjectRef(secondary, new Revision(revision)), readReference(secondary));
            given().get(path + "/actions").then().statusCode(200).body("$.size()", is(0));
            given().queryParam("includeLinked", true).get(path + "/actions").then().statusCode(200)
                .body("$.size()", is(1)).body("[0].id", is(action.toString())).body("[0].revision", is(5));
        }
        given().get("/api/v1/projects/" + primary + "/actions").then().statusCode(200)
            .body("$.size()", is(1)).body("[0].id", is(action.toString()));
        assertEquals(new ProjectRef(primary, new Revision(4)), readReference(primary));
    }

    @Test
    void emptyProjectRejectsStaleUpdatesAndForbiddenReferencesWithoutWrites() {
        var access = new ReplayAssertions(entityManager, actorProvider, authorization, ADMIN_ACTOR, USER_ACTOR);
        var created = given().contentType(ContentType.JSON).header("Idempotency-Key", "empty")
            .body(new ProjectCreateRequest("Empty", null)).post("/api/v1/projects").then().statusCode(201).extract();
        String path = created.header("Location");
        String id = created.path("id");
        given().contentType(ContentType.JSON).header("Idempotency-Key", "rename")
            .header("If-Match", created.header("ETag")).body(java.util.Map.of("name", "Renamed"))
            .patch(path).then().statusCode(200).header("ETag", "\"1\"").body("id", is(id));
        given().get(path + "/actions?includeLinked=true").then().statusCode(200).body("$.size()", is(0));
        var before = access.snapshot();
        given().contentType(ContentType.JSON).header("Idempotency-Key", "stale")
            .header("If-Match", created.header("ETag")).body(java.util.Map.of("name", "Stale"))
            .patch(path).then().statusCode(412).header("ETag", "\"1\"");
        assertEquals(before, access.snapshot());
        access.checkProjectAccess(() -> given().contentType(ContentType.JSON).header("Idempotency-Key", "denied")
            .body(java.util.Map.of("title", "Forbidden", "primaryProjectId", id)).post("/api/v1/actions"));
        access.checkProjectAccess(() -> given().get(path + "/actions?includeLinked=true"));
        access.checkReadAccess(() -> given().get(path + "/actions"), "action");
        given().get(path).then().statusCode(200).body("name", is("Renamed")).body("revision", is(1));
    }

    @Test
    void testFullProjectLifecycle() {
        String idempotencyKey = UUID.randomUUID().toString();

        // 1. Create Project
        String projectId = given()
            .header("Idempotency-Key", idempotencyKey)
            .contentType(ContentType.JSON)
            .body(new ProjectCreateRequest("Test Project", "Initial Description"))
            .when().post("/api/v1/projects")
            .then()
            .log().ifValidationFails()
            .statusCode(201)
            .header("Location", containsString("/api/v1/projects/"))
            .header("ETag", any(String.class))
            .body("name", is("Test Project"))
            .body("status", is("INCUBATION"))
            .extract().path("id");

        String etag = given()
            .pathParam("id", projectId)
            .when().get("/api/v1/projects/{id}")
            .then().statusCode(200).header("ETag", any(String.class)).extract().header("ETag");

        // 2. List Projects (Admin)
        given()
            .when().get("/api/v1/projects")
            .then()
            .statusCode(200)
            .body("$.size()", is(1))
            .body("[0].id", is(projectId));

        // 3. Get Project
        String currentEtag = given()
            .pathParam("id", projectId)
            .when().get("/api/v1/projects/{id}")
            .then()
            .statusCode(200)
            .body("name", is("Test Project"))
            .header("ETag", is(etag))
            .extract().header("ETag");

        // 4. Patch Project (Success)
        String patchIdempotencyKey = UUID.randomUUID().toString();
        given()
            .pathParam("id", projectId)
            .header("Idempotency-Key", patchIdempotencyKey)
            .header("If-Match", currentEtag)
            .contentType(ContentType.JSON)
            .body(new ProjectPatchRequest("Updated Name", null, ProjectStatus.ACTIVE))
            .when().patch("/api/v1/projects/{id}")
            .then()
            .statusCode(200)
            .body("name", is("Updated Name"))
            .body("status", is("ACTIVE"));

        // 5. Patch Project (Precondition Failed - Wrong ETag)
        given()
            .pathParam("id", projectId)
            .header("Idempotency-Key", UUID.randomUUID().toString())
            .header("If-Match", "\"999\"")
            .contentType(ContentType.JSON)
            .body(new ProjectPatchRequest("Should Fail", null, null))
            .when().patch("/api/v1/projects/{id}")
            .then()
            .statusCode(412);

        // 6. Patch Project (Precondition Required - Missing If-Match)
        given()
            .pathParam("id", projectId)
            .header("Idempotency-Key", UUID.randomUUID().toString())
            .contentType(ContentType.JSON)
            .body(new ProjectPatchRequest("Should Fail", null, null))
            .when().patch("/api/v1/projects/{id}")
            .then()
            .statusCode(428);

        // 7. Visibility (Other user)
        Mockito.when(actorProvider.getCurrentActor()).thenReturn(USER_ACTOR);
        Mockito.doReturn(true).when(authorization).isAuthorized(Mockito.eq(USER_ACTOR),
                Mockito.argThat(target -> target != null && target.kind() == Kind.PROJECT), Mockito.eq("read"));

        given()
            .when().get("/api/v1/projects")
            .then()
            .statusCode(200)
            .body("$.size()", is(0));

        given()
            .pathParam("id", projectId)
            .when().get("/api/v1/projects/{id}")
            .then()
            .statusCode(404);

        // 8. Idempotency (Replay Create)
        Mockito.when(actorProvider.getCurrentActor()).thenReturn(ADMIN_ACTOR);
        given()
            .header("Idempotency-Key", idempotencyKey)
            .contentType(ContentType.JSON)
            .body(new ProjectCreateRequest("Test Project", "Initial Description"))
            .when().post("/api/v1/projects")
            .then()
            .statusCode(201)
            .body("id", is(projectId));

        // 9. Idempotency (Conflict - Same key, different body)
        given()
            .header("Idempotency-Key", idempotencyKey)
            .contentType(ContentType.JSON)
            .body(new ProjectCreateRequest("Different Project", "Different Description"))
            .when().post("/api/v1/projects")
            .then()
            .statusCode(409);
    }

    @Test
    void testAudit() {
        String idempotencyKey = UUID.randomUUID().toString();
        given()
            .header("Idempotency-Key", idempotencyKey)
            .contentType(ContentType.JSON)
            .body(new ProjectCreateRequest("Audited Project", "Desc"))
            .when().post("/api/v1/projects")
            .then()
            .statusCode(201);

        // Check DB for audit log
        long count = (long) entityManager.createQuery("SELECT count(a) FROM AuditLog a WHERE a.action = 'CREATE' AND a.resource LIKE 'project/%'").getSingleResult();
        assertEquals(1, count);

        // Replay should not add audit log
        given()
            .header("Idempotency-Key", idempotencyKey)
            .contentType(ContentType.JSON)
            .body(new ProjectCreateRequest("Audited Project", "Desc"))
            .when().post("/api/v1/projects")
            .then()
            .statusCode(201);

        count = (long) entityManager.createQuery("SELECT count(a) FROM AuditLog a WHERE a.action = 'CREATE' AND a.resource LIKE 'project/%'").getSingleResult();
        assertEquals(1, count);
    }

    private Supplier<Response> historicalCreation(ProjectCreateRequest request) {
        return () -> given().header("Idempotency-Key", "old").contentType(ContentType.JSON)
            .body(request).post("/api/v1/projects");
    }

    @ParameterizedTest
    @org.junit.jupiter.params.provider.NullSource
    @org.junit.jupiter.params.provider.ValueSource(strings = {"{}", "{\"id\":null}", "{\"id\":\"invalid\"}"})
    void incompleteHistoricalCreationRemainsReserved(String body) {
        var request = new ProjectCreateRequest("Original", null);
        var create = historicalCreation(request);
        var initial = create.get().then().statusCode(201).extract();
        var keyType = org.jaalon.iacockpit.core.idempotency.IdempotencyKey.class;
        io.quarkus.narayana.jta.QuarkusTransaction.requiringNew().run(() -> {
            var key = entityManager.find(keyType, "old");
            key.requestHash = String.valueOf(request.toString().hashCode());
            key.responseHeaders = null;
            key.responseBody = body;
        });

        create.get().then().statusCode(409);
        assertEquals(body, entityManager.find(keyType, "old").responseBody);
        given().get("/api/v1/projects/" + initial.path("id")).then().statusCode(200)
            .header("ETag", initial.header("ETag")).body("name", is("Original"));
        assertEquals(1L, entityManager.createQuery("select count(p) from Project p").getSingleResult());
        assertEquals(1L, entityManager.createQuery("select count(a) from AuditLog a").getSingleResult());
    }

    @Test
    void forbiddenResponsePreservesProblemDetails() {
        Mockito.when(actorProvider.getCurrentActor()).thenReturn(USER_ACTOR);
        given().get("/api/v1/projects").then().statusCode(403).contentType("application/problem+json")
            .body("type", is("https://iacockpit.jaalon.org/errors/unauthorized"))
            .body("title", is("Forbidden")).body("status", is(403))
            .body("detail", is("Actor other-user is not authorized to read on project"))
            .body("instance", nullValue());
    }
}
