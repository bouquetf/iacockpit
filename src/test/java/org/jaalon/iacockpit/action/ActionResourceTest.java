package org.jaalon.iacockpit.action;

import org.jaalon.iacockpit.InputValidationAssertions;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.jaalon.iacockpit.ConcurrentPatchAssertions;
import org.jaalon.iacockpit.audit.AuditService;
import io.quarkus.test.InjectMock;
import io.quarkus.narayana.jta.QuarkusTransaction;
import io.quarkus.test.junit.mockito.InjectSpy;
import io.restassured.response.Response;
import io.restassured.specification.RequestSpecification;
import java.util.function.Function;
import org.jaalon.iacockpit.core.contract.ResourceId.Kind;
import org.jaalon.iacockpit.gateway.policy.Access;
import org.jaalon.iacockpit.gateway.policy.AuthorizationService;
import org.jaalon.iacockpit.gateway.ReplayAssertions;
import java.util.function.Supplier;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.params.provider.ValueSource;
import io.quarkus.test.junit.QuarkusTest;
import io.restassured.http.ContentType;
import jakarta.inject.Inject;
import jakarta.persistence.EntityManager;
import org.jaalon.iacockpit.core.identity.Actor;
import org.jaalon.iacockpit.core.identity.ActorProvider;
import org.jaalon.iacockpit.project.ProjectCreateRequest;
import org.jaalon.iacockpit.project.Project;
import org.hibernate.SessionFactory;
import org.hibernate.stat.Statistics;
import java.util.HashSet;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.Mockito;

import java.util.List;
import java.util.Map;
import java.util.UUID;

import static io.restassured.RestAssured.given;
import static org.hamcrest.CoreMatchers.*;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;

@QuarkusTest
public class ActionResourceTest {

    @ParameterizedTest
    @CsvSource({"false,key", "true,key", "false,title", "true,title", "false,missing", "false,blank", "true,blank"})
    void inputLimits(boolean patch, String invalid) {
        InputValidationAssertions.check(entityManager, "Action", "title", patch, invalid);
    }

    @ParameterizedTest
    @CsvSource({"false,timeZone", "true,timeZone", "false,precision", "true,precision", "false,state", "true,state"})
    void scheduleLimits(boolean patch, String field) {
        String path = "/api/v1/actions";
        Response original = patch ? given().contentType(ContentType.JSON).header("Idempotency-Key", "initial")
            .body(Map.of("title", "original", "schedule", Map.of("state", "PLANNED")))
            .post(path).then().statusCode(201).extract().response() : null;
        String value = "x".repeat(50);
        saveSchedule(path, original, field, value + "x").then().statusCode(400);

        int initialCount = patch ? 1 : 0;
        InputValidationAssertions.assertCounts(entityManager, "Action", initialCount, initialCount);
        assertEquals((long) initialCount, entityManager.createQuery("select count(p) from ActionPlanning p").getSingleResult());
        if (patch) {
            given().get(original.header("Location")).then().statusCode(200)
                .header("ETag", original.header("ETag")).body("revision", is(original.jsonPath().getInt("revision")))
                .body("title", is("original")).body("state", is("OPEN"))
                .body("schedule", is(original.jsonPath().getMap("schedule")));
        }

        Response saved = saveSchedule(path, original, field, value).then().statusCode(patch ? 200 : 201)
            .body("state", is("OPEN")).body("schedule." + field, is(value)).extract().response();
        InputValidationAssertions.assertCounts(entityManager, "Action", 1, initialCount + 1);
        assertEquals(0L, entityManager.createQuery("""
            select count(a) from AuditLog a where a.details like :secret
            """, Long.class).setParameter("secret", "%" + value + "%").getSingleResult());
        String location = path + "/" + saved.path("id");
        given().get(location).then().statusCode(200).header("ETag", saved.header("ETag"))
            .body("state", is("OPEN")).body("schedule." + field, is(value));
        given().contentType(ContentType.JSON).header("Idempotency-Key", "rename")
            .header("If-Match", saved.header("ETag")).body(Map.of("title", "renamed"))
            .patch(location).then().statusCode(200).body("title", is("renamed"))
            .body("state", is("OPEN")).body("schedule", is(saved.jsonPath().getMap("schedule")));
    }

    private Response saveSchedule(String path, Response original, String field, String value) {
        var request = given().contentType(ContentType.JSON).header("Idempotency-Key", "retry")
            .body(Map.of("title", "scheduled", "schedule", Map.of(field, value)));
        return original == null ? request.post(path)
            : request.header("If-Match", original.header("ETag")).patch(original.header("Location"));
    }

    @ParameterizedTest
    @org.junit.jupiter.params.provider.ValueSource(booleans = {false, true})
    void linkKeyLimits(boolean remove) {
        String project = given().contentType(ContentType.JSON).header("Idempotency-Key", "project")
            .body(new ProjectCreateRequest("project", null)).post("/api/v1/projects")
            .then().statusCode(201).extract().path("id");
        Response action = given().contentType(ContentType.JSON).header("Idempotency-Key", "action")
            .body("{\"title\":\"test\"}").post("/api/v1/actions").then().statusCode(201).extract().response();
        String path = action.header("Location") + "/project-links";
        var body = new ActionProjectLinkRequest(UUID.fromString(project));
        String etag = remove ? given().contentType(ContentType.JSON).header("Idempotency-Key", "link")
            .header("If-Match", action.header("ETag")).body(body).post(path).then().statusCode(204)
            .extract().header("ETag") : action.header("ETag");
        java.util.function.Function<String, Response> send = key -> {
            var request = given().header("If-Match", etag).header("Idempotency-Key", key);
            return remove ? request.delete(path + "/" + project) : request.contentType(ContentType.JSON).body(body).post(path);
        };
        send.apply("k".repeat(256)).then().statusCode(400);
        given().get(action.header("Location")).then().statusCode(200).header("ETag", etag);
        InputValidationAssertions.assertCounts(entityManager, "ActionProjectLink", remove ? 1 : 0, remove ? 3 : 2);
        String next = send.apply("k".repeat(255)).then().statusCode(204).extract().header("ETag");
        send.apply("k".repeat(255)).then().statusCode(204).header("ETag", next);
        InputValidationAssertions.assertCounts(entityManager, "ActionProjectLink", remove ? 0 : 1, remove ? 4 : 3);
    }

    @InjectSpy
    AuditService audit;

    @InjectSpy
    ActionProjectLinkRepository links;

    enum LinkRace { BOTH_READ, BEFORE_LINK_LOOKUP, BEFORE_PROJECT_CHECK }

    static Object[][] linkRaces() {
        return new Object[][] {
            {false, LinkRace.BOTH_READ},
            {true, LinkRace.BOTH_READ},
            {false, LinkRace.BEFORE_LINK_LOOKUP},
            {true, LinkRace.BEFORE_LINK_LOOKUP},
            {true, LinkRace.BEFORE_PROJECT_CHECK}
        };
    }

    @ParameterizedTest
    @org.junit.jupiter.params.provider.MethodSource("linkRaces")
    void concurrentCommandsOnSameLinkCommitOnce(boolean remove, LinkRace race) throws Exception {
        UUID a = createProject("A"), b = createProject("B");
        var created = given().header("Idempotency-Key", "create").contentType(ContentType.JSON)
            .body(new ActionCreateRequest("Initial", null, a, null)).post("/api/v1/actions")
            .then().statusCode(201).extract();
        String id = created.path("id");
        String path = "/api/v1/actions/" + id;
        String etag = remove ? link(path, created.header("ETag"), b).then().statusCode(204)
            .extract().header("ETag") : created.header("ETag");

        var linkId = new ActionProjectLink.Id(UUID.fromString(id), b);
        var parentRead = new CountDownLatch(1);
        var committed = new CountDownLatch(1);
        if (race != LinkRace.BOTH_READ) {
            var pauseFirst = Mockito.doAnswer(call -> {
                parentRead.countDown();
                if (!committed.await(10, TimeUnit.SECONDS)) throw new AssertionError("Commit timed out");
                return call.callRealMethod();
            }).doCallRealMethod();
            if (race == LinkRace.BEFORE_PROJECT_CHECK) {
                // checkProjects can already load the link into the persistence context before DELETE.
                pauseFirst.when(links).findByActionId(UUID.fromString(id));
            } else {
                pauseFirst.when(links).findByIdOptional(linkId);
            }
        } else {
            var bothRead = new CyclicBarrier(2);
            Mockito.doAnswer(call -> {
                var result = (java.util.Optional<?>) call.callRealMethod();
                assertEquals(remove, result.isPresent());
                bothRead.await(10, TimeUnit.SECONDS);
                return result;
            }).when(links).findByIdOptional(linkId);
        }

        java.util.function.Function<String, Response> send = key -> {
            var request = given().header("If-Match", etag).header("Idempotency-Key", key);
            return remove ? request.delete(path + "/project-links/" + b)
                : request.contentType(ContentType.JSON).body(new ActionProjectLinkRequest(b)).post(path + "/project-links");
        };
        try (var pool = Executors.newFixedThreadPool(2)) {
            var first = pool.submit(() -> send.apply("first"));
            if (race != LinkRace.BOTH_READ && !parentRead.await(10, TimeUnit.SECONDS)) {
                throw new AssertionError("Parent read timed out");
            }
            var second = pool.submit(() -> {
                try {
                    return send.apply("second");
                } finally {
                    committed.countDown();
                }
            });
            var one = first.get(15, TimeUnit.SECONDS);
            var two = second.get(15, TimeUnit.SECONDS);
            boolean firstWon = one.statusCode() == 204;
            if (race != LinkRace.BOTH_READ) assertFalse(firstWon);
            (firstWon ? two : one).then().statusCode(412).header("ETag", (firstWon ? one : two).header("ETag"));
            String next = (firstWon ? one : two).then().statusCode(204).extract().header("ETag");
            int revision = Integer.parseInt(etag.replace("\"", "")) + 1;
            assertEquals(revision, Integer.parseInt(next.replace("\"", "")));
            send.apply(firstWon ? "first" : "second").then().statusCode(204).header("ETag", next);
            Mockito.reset(links);
            var repeat = given().header("If-Match", next).header("Idempotency-Key", "repeat");
            if (remove) {
                repeat.delete(path + "/project-links/" + b).then().statusCode(404);
            } else {
                repeat.contentType(ContentType.JSON).body(new ActionProjectLinkRequest(b))
                    .post(path + "/project-links").then().statusCode(409);
            }
            given().get(path).then().statusCode(200).header("ETag", next)
                .body("revision", is(revision)).body("primaryProjectId", is(a.toString()));
            given().queryParam("includeLinked", true).get("/api/v1/projects/{id}/actions", b)
                .then().statusCode(200).body("id", is(remove ? List.of() : List.of(id)));
            assertEquals(remove ? List.of() : List.of(b), linkedProjects(id));
            assertEquals(remove ? List.of("CREATE", "LINK_ADDED", "LINK_REMOVED")
                : List.of("CREATE", "LINK_ADDED"), auditEvents(id));
        }
    }

    private UUID createProject(String name) {
        return UUID.fromString(given().header("Idempotency-Key", name).contentType(ContentType.JSON)
            .body(new ProjectCreateRequest(name, null)).post("/api/v1/projects")
            .then().statusCode(201).extract().path("id"));
    }

    private Response link(String path, String etag, UUID project) {
        return given().header("If-Match", etag).header("Idempotency-Key", "link-" + project)
            .contentType(ContentType.JSON).body(new ActionProjectLinkRequest(project)).post(path + "/project-links");
    }

    private List<UUID> linkedProjects(String id) {
        return entityManager.createQuery("select l.id.projectId from ActionProjectLink l where l.id.actionId = :id",
            UUID.class).setParameter("id", UUID.fromString(id)).getResultList();
    }

    private List<String> auditEvents(String id) {
        var actions = entityManager.createQuery("select a.action from AuditLog a where a.resource = :resource order by a.id",
            String.class).setParameter("resource", "action/" + id).getResultList();
        assertEquals(actions, entityManager.createNativeQuery("""
            select operation from mutation_events
            where resource_kind = 'ACTION' and resource_id = ?1 order by revision
            """).setParameter(1, UUID.fromString(id)).getResultList());
        return actions;
    }

    @ParameterizedTest
    @ValueSource(strings = {"{}", "{\"projectId\":null}"})
    void missingLinkTargetLeavesRevisionAndKeyAvailable(String body) {
        UUID primary = createProject("Primary"), secondary = createProject("Secondary");
        var created = given().header("Idempotency-Key", "create").contentType(ContentType.JSON)
            .body(new ActionCreateRequest("Initial", null, primary, null)).post("/api/v1/actions")
            .then().statusCode(201).extract();
        String id = created.path("id");
        String path = "/api/v1/actions/" + id;
        String etag = created.header("ETag");
        given().header("If-Match", etag).header("Idempotency-Key", "link-" + secondary)
            .contentType(ContentType.JSON).body(body).post(path + "/project-links").then().statusCode(400);
        InputValidationAssertions.assertCounts(entityManager, "ActionProjectLink", 0, 3);
        given().get(path).then().statusCode(200).header("ETag", etag);

        link(path, etag, secondary).then().statusCode(204);
        assertEquals(List.of(secondary), linkedProjects(id));
        InputValidationAssertions.assertCounts(entityManager, "ActionProjectLink", 1, 4);
    }

    @Test
    void primaryAndSecondaryProjectsAreMutuallyExclusive() {
        UUID a = createProject("A"), b = createProject("B"), c = createProject("C");
        var created = given().header("Idempotency-Key", "create").contentType(ContentType.JSON)
            .body(new ActionCreateRequest("Initial", null, a, null)).post("/api/v1/actions")
            .then().statusCode(201).extract();
        String id = created.path("id");
        String path = "/api/v1/actions/" + id;
        String initial = created.header("ETag");
        link(path, initial, a).then().statusCode(409);
        String current = link(path, initial, b).then().statusCode(204).extract().header("ETag");
        var promotion = new ActionPatchRequest("Rejected", null, null, b, null);
        patchAction(path, initial, "stale", promotion).then().statusCode(412);
        var refused = patchAction(path, current, "promote", promotion);
        assertEquals(List.of(b), linkedProjects(id));
        assertEquals(409, refused.statusCode(), refused.asString());
        given().get(path).then().statusCode(200).header("ETag", current)
            .body("id", is(id)).body("primaryProjectId", is(a.toString())).body("title", is("Initial"));
        assertEquals(List.of("CREATE", "LINK_ADDED"), auditEvents(id));

        var transfer = new ActionPatchRequest(null, null, null, c, null);
        String next = patchAction(path, current, "transfer", transfer).then().statusCode(200)
            .body("id", is(id)).body("primaryProjectId", is(c.toString())).extract().header("ETag");
        patchAction(path, current, "transfer", transfer).then().statusCode(200).header("ETag", next);
        assertEquals(List.of("CREATE", "LINK_ADDED", "UPDATE"), auditEvents(id));
        assertEquals(List.of(b), linkedProjects(id));
        for (boolean include : List.of(false, true)) {
            for (UUID project : List.of(a, b, c)) {
                var expected = project.equals(c) || (include && project.equals(b)) ? List.of(id) : List.of();
                given().queryParam("includeLinked", include).get("/api/v1/projects/{id}/actions", project)
                    .then().statusCode(200).body("id", is(expected));
            }
        }
    }

    @Test
    void bothReadPathsUseOneCompleteCommittedRevision() throws Exception {
        UUID project = createProject("Project");
        var created = given().contentType(ContentType.JSON).header("Idempotency-Key", "initial")
            .body(Map.of("title", "Initial", "primaryProjectId", project, "schedule", Map.of("timeZone", "UTC")))
            .post("/api/v1/actions").then().statusCode(201).extract();
        UUID id = UUID.fromString(created.path("id"));
        long initial = ConcurrentPatchAssertions.revision(created.header("ETag"));
        var flushed = new CountDownLatch(1);
        var release = new CountDownLatch(1);
        try (var pool = Executors.newSingleThreadExecutor()) {
            var writer = pool.submit(() -> QuarkusTransaction.requiringNew().run(() -> {
                var action = entityManager.find(Action.class, id);
                action.title = "Updated";
                action.planning.timezone = "Europe/Paris";
                entityManager.flush();
                flushed.countDown();
                try {
                    if (!release.await(10, TimeUnit.SECONDS)) throw new AssertionError("Reader timed out");
                } catch (InterruptedException interrupted) {
                    Thread.currentThread().interrupt();
                    throw new AssertionError(interrupted);
                }
            }));
            try {
                if (!flushed.await(10, TimeUnit.SECONDS)) throw new AssertionError("Writer timed out");
                assertBothPaths(project, id, initial, "Initial", "UTC");
            } finally {
                release.countDown();
            }
            writer.get(10, TimeUnit.SECONDS);
        }
        assertBothPaths(project, id, initial + 1, "Updated", "Europe/Paris");
    }

    private void assertBothPaths(UUID project, UUID id, long revision, String title, String zone) {
        var direct = given().get("/api/v1/actions/{id}", id).then().statusCode(200)
            .header("ETag", "\"" + revision + "\"").body("title", is(title), "schedule.timeZone", is(zone))
            .extract().jsonPath().getMap("$");
        var indirect = given().get("/api/v1/projects/{project}/actions", project).then().statusCode(200)
            .body("size()", is(1)).extract().jsonPath().getMap("[0]");
        assertEquals(direct, indirect);
        assertEquals(revision, ((Number) direct.get("revision")).longValue());
    }

    @Test
    void itemDenialCoversTheProjectAliasAndReplay() {
        UUID project = createProject("Project");
        Supplier<Response> create = () -> given().contentType(ContentType.JSON).header("Idempotency-Key", "initial")
            .body(Map.of("title", "Private", "primaryProjectId", project)).post("/api/v1/actions");
        var created = create.get().then().statusCode(201).extract();
        UUID id = UUID.fromString(created.path("id"));
        var target = Access.item("action", id, "read").orElseThrow();
        Mockito.doReturn(false).when(authorization).isAuthorized(ADMIN_ACTOR, target, "read");
        given().get("/api/v1/actions/{id}", id).then().statusCode(403).body(not(containsString("Private")));
        given().get("/api/v1/projects/{id}/actions", project).then().statusCode(403).body(not(containsString("Private")));
        create.get().then().statusCode(403).body(not(containsString("Private")));
        Mockito.reset(authorization);
        var reference = Access.item("project", project, "read").orElseThrow();
        Mockito.doReturn(false).when(authorization).isAuthorized(ADMIN_ACTOR, reference, "read");
        given().get("/api/v1/projects/{id}", project).then().statusCode(403);
        create.get().then().statusCode(403).body(not(containsString("Private")));
        assertEquals(List.of("CREATE"), auditEvents(id.toString()));
    }

    @Test
    void concurrentPatchesCommitOnlyOneUpdate() throws Exception {
        ConcurrentPatchAssertions.check(audit, entityManager, "action", "title");
    }

    @Test
    void concurrentFirstSchedulesCommitOnlyOneUpdate() throws Exception {
        var created = given().header("Idempotency-Key", "create").contentType(ContentType.JSON)
            .body(Map.of("title", "Initial")).post("/api/v1/actions").then().statusCode(201).extract();
        String id = created.path("id");
        String path = "/api/v1/actions/" + id;
        String initial = created.header("ETag");
        Supplier<Response> utc = () -> schedulePatch(path, initial, "UTC");
        Supplier<Response> paris = () -> schedulePatch(path, initial, "Europe/Paris");
        var winner = ConcurrentPatchAssertions.race(audit, "action/" + id, utc, paris);
        String zone = winner.firstWon() ? "UTC" : "Europe/Paris";
        var updated = winner.response().then().body("schedule.timeZone", is(zone)).extract();
        String current = updated.header("ETag");
        assertEquals(ConcurrentPatchAssertions.revision(initial) + 1, ConcurrentPatchAssertions.revision(current));
        (winner.firstWon() ? utc : paris).get().then().statusCode(200)
            .header("ETag", current).body(is(updated.asString()));
        given().get(path).then().statusCode(200).header("ETag", current).body("schedule.timeZone", is(zone));
        assertEquals(List.of(zone), entityManager.createQuery(
            "select p.timezone from ActionPlanning p where p.actionId = :id", String.class)
            .setParameter("id", UUID.fromString(id)).getResultList());
        assertEquals(List.of("CREATE", "UPDATE"), auditEvents(id));
    }

    private Response schedulePatch(String path, String initial, String zone) {
        return given().header("Idempotency-Key", zone).header("If-Match", initial)
            .contentType(ContentType.JSON).body(Map.of("schedule", Map.of("timeZone", zone))).patch(path);
    }

    @ParameterizedTest
    @ValueSource(booleans = {true, false})
    void concurrentLinkAndPromotionCommitOnlyOneRole(boolean promotionWins) throws Exception {
        UUID a = createProject("A"), b = createProject("B");
        var created = given().header("Idempotency-Key", "create").contentType(ContentType.JSON)
            .body(new ActionCreateRequest("Initial", null, a, null)).post("/api/v1/actions")
            .then().statusCode(201).extract();
        String id = created.path("id");
        String path = "/api/v1/actions/" + id;
        String etag = created.header("ETag");
        Supplier<Response> promote = () -> patchAction(path, etag, "promote",
            new ActionPatchRequest(null, null, null, b, null));
        Supplier<Response> link = () -> link(path, etag, b);

        // Pause the losing transaction after validation, before flushing the action version.
        var ready = new CountDownLatch(1);
        var resume = new CountDownLatch(1);
        Mockito.doAnswer(call -> {
            ready.countDown();
            if (!resume.await(10, TimeUnit.SECONDS)) throw new AssertionError("Winner did not commit");
            return call.callRealMethod();
        }).when(audit).log(Mockito.eq(promotionWins ? "LINK_ADDED" : "UPDATE"),
            Mockito.eq("action/" + id), Mockito.anyString());
        String current;
        try (var pool = Executors.newSingleThreadExecutor()) {
            var loser = pool.submit((promotionWins ? link : promote)::get);
            try {
                if (!ready.await(10, TimeUnit.SECONDS)) throw new AssertionError("Loser did not reach audit");
                current = (promotionWins ? promote : link).get().then().statusCode(promotionWins ? 200 : 204)
                    .extract().header("ETag");
            } finally {
                resume.countDown();
            }
            loser.get(10, TimeUnit.SECONDS).then().statusCode(412).header("ETag", current);
        }
        given().get(path).then().statusCode(200).header("ETag", current)
            .body("primaryProjectId", is((promotionWins ? b : a).toString()));
        assertEquals(promotionWins ? List.of() : List.of(b), linkedProjects(id));
        assertEquals(List.of("CREATE", promotionWins ? "UPDATE" : "LINK_ADDED"), auditEvents(id));
    }

    @InjectSpy
    AuthorizationService authorization;

    @Test
    void outageOnlyOnProjectReferenceHidesActionAndRejectsWrite() {
        UUID project = createProject("Private");
        var created = given().contentType(ContentType.JSON).header("Idempotency-Key", "initial")
            .body(new ActionCreateRequest("Private", null, project, null))
            .post("/api/v1/actions").then().statusCode(201).extract();
        String path = "/api/v1/actions/" + created.path("id");
        Mockito.doThrow(new IllegalStateException("Private detail")).when(authorization).isAuthorized(
            Mockito.any(), Mockito.eq(Access.item("project-reference", project, "read").orElseThrow()), Mockito.eq("read"));
        given().get(path).then().statusCode(503).body(is("")).header("ETag", nullValue());
        patchAction(path, created.header("ETag"), "failed", new ActionPatchRequest("New", null, null, null, null))
            .then().statusCode(503).body(is("")).header("ETag", nullValue());
        Mockito.reset(authorization);
        given().get(path).then().statusCode(200).header("ETag", created.header("ETag")).body("title", is("Private"));
        assertEquals(List.of("CREATE"), auditEvents(created.path("id")));
        assertEquals(0L, entityManager.createQuery(
            "select count(k) from IdempotencyKey k where k.key = 'failed'", Long.class).getSingleResult());
    }

    @Test
    void completedActionRejectsReopeningAtomically() {
        InputValidationAssertions.checkTerminalState(entityManager, "Action", "title", "state", "COMPLETED", "OPEN");
    }

    @ParameterizedTest
    @ValueSource(strings = {"project", "action", "add", "remove"})
    void modificationRequiresIfMatch(String operation) {
        UUID primary = createProject("Primary"), secondary = createProject("Secondary");
        var created = given().header("Idempotency-Key", "create").contentType(ContentType.JSON)
            .body(new ActionCreateRequest("Initial", null, primary, null)).post("/api/v1/actions")
            .then().statusCode(201).extract();
        String id = created.path("id");
        String action = "/api/v1/actions/" + id;
        String path = action + "/project-links";
        boolean remove = operation.equals("remove");
        if (remove) link(action, created.header("ETag"), secondary).then().statusCode(204);
        String url = operation.equals("project") ? "/api/v1/projects/" + primary : action;
        String field = switch (operation) {
            case "project" -> "name";
            case "action" -> "title";
            default -> null;
        };
        Function<RequestSpecification, Response> command = request -> switch (operation) {
            case "add" -> request.contentType(ContentType.JSON)
                .body(new ActionProjectLinkRequest(secondary)).post(path);
            case "remove" -> request.delete(path + "/" + secondary);
            default -> request.contentType(ContentType.JSON)
                .body(Map.of(java.util.Objects.requireNonNull(field), "edited")).patch(url);
        };
        Runnable checkLinks = () -> assertEquals(remove ? List.of(secondary) : List.of(), linkedProjects(id));
        checkMalformedRevision(url, command, checkLinks);
        InputValidationAssertions.checkIfMatch(entityManager, url, field, command, checkLinks);
        assertEquals(operation.equals("add") ? List.of(secondary) : List.of(), linkedProjects(id));
        given().get(action).then().statusCode(200).body("primaryProjectId", is(primary.toString()));
    }

    private void checkMalformedRevision(String url, Function<RequestSpecification, Response> command,
                                        Runnable checkLinks) {
        int revision = given().get(url).then().statusCode(200).extract().path("revision");
        for (int i = revision; i < 12; i++) {
            given().header("Idempotency-Key", "edit-" + i).header("If-Match", Integer.toString(i))
                .contentType(ContentType.JSON).body(Map.of("description", "Edit " + i))
                .patch(url).then().statusCode(200).body("revision", is(i + 1));
        }
        String before = given().get(url).then().statusCode(200).header("ETag", "\"12\"").extract().asString();
        Supplier<Long> audits = () -> entityManager.createQuery("select count(a) from AuditLog a", Long.class)
            .getSingleResult();
        long count = audits.get();
        for (String invalid : List.of("\"1\"2\"", "\"12", "12\"", "+12", "-12", "9223372036854775808")) {
            command.apply(given().header("Idempotency-Key", UUID.randomUUID().toString()).header("If-Match", invalid))
                .then().statusCode(400);
        }
        given().get(url).then().statusCode(200).header("ETag", "\"12\"").body(is(before));
        checkLinks.run();
        assertEquals(count, audits.get());
    }

    @Test
    void actionResponseContracts() throws Exception {
        var schema = mapper.readTree(given().get("/q/openapi?format=json")
            .then().statusCode(200).extract().asString());
        assertEquals(mapper.valueToTree(List.of("projectId")),
            schema.at("/components/schemas/ActionProjectLinkRequest/required"));
        InputValidationAssertions.assertProblemContract(schema, "/api/v1/actions");
        var paths = schema.required("paths");
        var collection = paths.required("/api/v1/actions");
        var action = paths.required("/api/v1/actions/{id}");
        InputValidationAssertions.assertIfMatch(action.required("patch"));
        InputValidationAssertions.assertIfMatch(paths.required("/api/v1/actions/{id}/project-links").required("post"));
        InputValidationAssertions.assertIfMatch(paths.required("/api/v1/actions/{id}/project-links/{projectId}")
            .required("delete"));
        for (String endpoint : List.of("/api/v1/projects", "/api/v1/projects/{id}",
            "/api/v1/projects/{projectId}/actions", "/api/v1/actions/{id}")) {
            var responses = paths.required(endpoint).required("get").required("responses");
            responses.required("200");
            responses.required("403");
            if (!endpoint.equals("/api/v1/projects")) responses.required("404");
        }
        var creation = collection.at("/post/responses/201");
        for (var responses : List.of(action.at("/patch/responses"),
            paths.required("/api/v1/actions/{id}/project-links").at("/post/responses"))) {
            responses.required("409");
            responses.required("412");
        }
        assertEquals("string", creation.at("/headers/Location/schema/type").asText());
        for (var response : List.of(creation, action.at("/get/responses/200"), action.at("/patch/responses/200"))) {
            assertEquals("#/components/schemas/ActionDTO", response.at("/content/application~1json/schema/$ref").asText());
            assertEquals("string", response.at("/headers/ETag/schema/type").asText());
        }
        for (var responses : List.of(
            paths.required("/api/v1/actions/{id}/project-links").at("/post/responses"),
            paths.required("/api/v1/actions/{id}/project-links/{projectId}").at("/delete/responses"))) {
            assertEquals("string", responses.at("/204/headers/ETag/schema/type").asText());
            assertFalse(responses.required("204").has("content"));
            assertFalse(responses.has("200"));
        }
    }

    @Test
    void actionReadsRequireEachPermissionEvenForOwner() {
        var access = new ReplayAssertions(entityManager, actorProvider, authorization, ADMIN_ACTOR, USER_ACTOR);
        UUID project = UUID.randomUUID();
        UUID action = UUID.randomUUID();
        QuarkusTransaction.requiringNew().run(() -> {
            entityManager.persist(new Project(project, "Target", null, ADMIN_ID));
            entityManager.persist(new Action(action, "Private", null, ADMIN_ID, project));
        });
        String path = "/api/v1/projects/" + project + "/actions";
        Supplier<Response> primary = () -> given().queryParam("includeLinked", false).get(path);
        Supplier<Response> linked = () -> given().queryParam("includeLinked", true).get(path);
        org.junit.jupiter.api.Assertions.assertAll(
            () -> access.checkReadAccess(() -> given().get("/api/v1/actions/" + action), "action"),
            () -> access.checkReadAccess(primary, "action"),
            () -> access.checkReadAccess(linked, "action"),
            () -> access.checkProjectAccess(() -> given().get("/api/v1/actions/" + action)),
            () -> access.checkProjectAccess(primary),
            () -> access.checkProjectAccess(linked));
    }

    @Test
    void projectActionReadsStayBounded() {
        UUID project = UUID.randomUUID();
        UUID other = UUID.randomUUID();
        UUID primary = UUID.randomUUID();
        UUID foreign = UUID.randomUUID();
        String path = "/api/v1/projects/" + project + "/actions";
        QuarkusTransaction.requiringNew().run(() -> {
            entityManager.persist(new Project(project, "Target", null, ADMIN_ID));
            entityManager.persist(new Project(other, "Other", null, ADMIN_ID));
            entityManager.persist(new Action(UUID.randomUUID(), "Excluded", null, ADMIN_ID, other));
            entityManager.persist(new Action(foreign, "Foreign primary", null, USER_ID, project));
            UUID linked = UUID.randomUUID();
            entityManager.persist(new Action(linked, "Foreign linked", null, USER_ID, other));
            entityManager.persist(new ActionProjectLink(linked, project));
        });
        given().get("/api/v1/actions/" + foreign).then().statusCode(404).body(is(""));
        given().queryParam("includeLinked", true).get(path).then().statusCode(200).body("size()", is(0));
        QuarkusTransaction.requiringNew().run(() ->
            entityManager.persist(new Action(primary, "Primary", null, ADMIN_ID, project)));

        var sessionFactory = (SessionFactory) entityManager.getEntityManagerFactory();
        Statistics stats = sessionFactory.getStatistics();
        boolean enabled = stats.isStatisticsEnabled();
        stats.setStatisticsEnabled(true);
        try {
            var linkedIds = new HashSet<String>();
            for (int count : List.of(1, 10, 100)) {
                QuarkusTransaction.requiringNew().run(() -> {
                    while (linkedIds.size() < count) {
                        UUID id = UUID.randomUUID();
                        entityManager.persist(new Action(id, "Linked", null, ADMIN_ID, other));
                        entityManager.persist(new ActionProjectLink(id, project));
                        linkedIds.add(id.toString());
                    }
                });
                long before = stats.getPrepareStatementCount();
                given().queryParam("includeLinked", false).get(path).then().statusCode(200)
                    .body("id", is(List.of(primary.toString())));
                long middle = stats.getPrepareStatementCount();
                var ids = given().queryParam("includeLinked", true).get(path).then().statusCode(200)
                    .body("size()", is(count + 1), "[0].id", is(primary.toString()),
                        "[1].primaryProjectId", is(other.toString()))
                    .extract().jsonPath().getList("id", String.class);
                long after = stats.getPrepareStatementCount();
                assertEquals(linkedIds, new HashSet<>(ids.subList(1, ids.size())));
                assertEquals(2L, middle - before, "includeLinked=false, links=" + count);
                assertEquals(2L, after - middle, "includeLinked=true, links=" + count);
            }
            // A redundant link must never duplicate the primary action.
            QuarkusTransaction.requiringNew().run(() ->
                entityManager.persist(new ActionProjectLink(primary, project)));
            given().queryParam("includeLinked", true).get(path).then().statusCode(200)
                .body("size()", is(101), "[0].id", is(primary.toString()));
            Mockito.when(actorProvider.getCurrentActor()).thenReturn(USER_ACTOR);
            Mockito.doReturn(true).when(authorization).isAuthorized(Mockito.eq(USER_ACTOR),
                Mockito.argThat(target -> target != null && target.kind() == Kind.PROJECT), Mockito.eq("read"));
            Mockito.doReturn(true).when(authorization).isAuthorized(Mockito.eq(USER_ACTOR),
                Mockito.argThat(target -> target != null && target.kind() == Kind.ACTION), Mockito.eq("read"));
            long before = stats.getPrepareStatementCount();
            given().queryParam("includeLinked", true).get(path).then().statusCode(404);
            assertEquals(1L, stats.getPrepareStatementCount() - before);
        } finally {
            stats.setStatisticsEnabled(enabled);
        }
    }

    @Test
    void replayRejectsAnotherTargetOrLinkPayload() {
        String path = "/api/v1/actions";
        String first = given().header("Idempotency-Key", "one").contentType(ContentType.JSON)
            .body(new ActionCreateRequest("First", null, null, null)).post(path)
            .then().statusCode(201).extract().path("id");
        var second = given().header("Idempotency-Key", "two").contentType(ContentType.JSON)
            .body(new ActionCreateRequest("Second", null, null, null)).post(path)
            .then().statusCode(201).extract();
        var request = new ActionPatchRequest("Updated", null, null, null, null);
        var update = patchAction(path + "/" + first, second.header("ETag"), "edit", request)
            .then().statusCode(200).extract();
        patchAction(path + "/" + second.path("id"), second.header("ETag"), "edit", request)
            .then().statusCode(409);
        String links = path + "/" + first + "/project-links";
        for (String name : List.of("A", "B")) {
            String project = given().header("Idempotency-Key", name).contentType(ContentType.JSON)
                .body(new ProjectCreateRequest(name, null)).post("/api/v1/projects")
                .then().statusCode(201).extract().path("id");
            given().header("Idempotency-Key", "link").header("If-Match", update.header("ETag"))
                .contentType(ContentType.JSON).body(new ActionProjectLinkRequest(UUID.fromString(project)))
                .post(links).then().statusCode(name.equals("A") ? 204 : 409);
        }
        assertEquals(1L, entityManager.createQuery("select count(l) from ActionProjectLink l").getSingleResult());
        assertEquals(6L, entityManager.createQuery("select count(a) from AuditLog a").getSingleResult());
    }

    @ParameterizedTest
    @ValueSource(booleans = {false, true})
    void actionReadsHideTransferredPrimaryProject(boolean viaLinkedProject) {
        UUID primary = UUID.randomUUID();
        UUID linked = UUID.randomUUID();
        UUID action = UUID.randomUUID();
        QuarkusTransaction.requiringNew().run(() -> {
            entityManager.persist(new Project(primary, "Primary", null, ADMIN_ID));
            entityManager.persist(new Project(linked, "Linked", null, ADMIN_ID));
            entityManager.persist(new Action(action, "Private", null, ADMIN_ID, primary));
            entityManager.persist(new ActionProjectLink(action, linked));
        });
        String path = viaLinkedProject ? "/api/v1/projects/" + linked + "/actions?includeLinked=true"
            : "/api/v1/actions/" + action;
        given().get(path).then().statusCode(200)
            .body(viaLinkedProject ? "[0].primaryProjectId" : "primaryProjectId", is(primary.toString()));

        QuarkusTransaction.requiringNew().run(() ->
            entityManager.find(Project.class, primary).ownerId = USER_ID);

        given().get(path).then().statusCode(404).body(is("")).header("ETag", nullValue());
        assertEquals(1L, entityManager.createQuery("select count(a) from Action a").getSingleResult());
        assertEquals(1L, entityManager.createQuery("select count(l) from ActionProjectLink l").getSingleResult());
        assertEquals(0L, entityManager.createQuery("select count(a) from AuditLog a").getSingleResult());
    }

    @Test
    void actionReplayChecksPrimaryProjectOwner() {
        String project = given().header("Idempotency-Key", "primary").contentType(ContentType.JSON)
            .body(new ProjectCreateRequest("Primary", null)).post("/api/v1/projects")
            .then().statusCode(201).extract().path("id");
        UUID id = UUID.fromString(project);
        Supplier<Response> create = () -> given().header("Idempotency-Key", "create")
            .contentType(ContentType.JSON).body(new ActionCreateRequest("Private", null, id, null))
            .post("/api/v1/actions");
        create.get().then().statusCode(201);
        io.quarkus.narayana.jta.QuarkusTransaction.requiringNew().run(() ->
            entityManager.createQuery("update Project set ownerId = :owner where id = :id")
                .setParameter("owner", USER_ID).setParameter("id", id).executeUpdate());
        create.get().then().statusCode(404).body(is(""));
        assertEquals(1L, entityManager.createQuery("select count(a) from Action a").getSingleResult());
        assertEquals(2L, entityManager.createQuery("select count(a) from AuditLog a").getSingleResult());
    }

    @Test
    void actionReplayChecksCurrentPermissions() {
        var replay = new ReplayAssertions(entityManager, actorProvider, authorization, ADMIN_ACTOR, USER_ACTOR);
        String path = "/api/v1/actions";
        Supplier<Response> create = () -> given().header("Idempotency-Key", "create")
            .contentType(ContentType.JSON).body(new ActionCreateRequest("Private", null, null, null)).post(path);
        var created = create.get().then().statusCode(201).extract();
        String action = path + "/" + created.path("id");
        replay.check(create, "action", "create", 201);
        replay.checkReadAccess(create, "action");

        Supplier<Response> patch = () -> given().header("Idempotency-Key", "patch")
            .header("If-Match", created.header("ETag")).contentType(ContentType.JSON)
            .body(new ActionPatchRequest("Changed", null, null, null, null)).patch(action);
        var updated = patch.get().then().statusCode(200).extract();
        replay.check(patch, "action", "update", 200);
        replay.checkReadAccess(patch, "action");

        String project = given().header("Idempotency-Key", "project").contentType(ContentType.JSON)
            .body(new ProjectCreateRequest("Secondary", null)).post("/api/v1/projects")
            .then().statusCode(201).extract().path("id");
        String links = action + "/project-links";
        Supplier<Response> add = () -> given().header("Idempotency-Key", "add")
            .header("If-Match", updated.header("ETag")).contentType(ContentType.JSON)
            .body(new ActionProjectLinkRequest(UUID.fromString(project))).post(links);
        var added = add.get().then().statusCode(204).extract();
        replay.check(add, "action", "link", 204);
        replay.checkReadAccess(add, "action");
        replay.checkProjectAccess(add);
        replay.checkProjectAccess(patch);
        replay.checkProjectAccess(create);

        String revision = given().get(action).then().statusCode(200).extract().header("ETag");
        Supplier<Response> remove = () -> given().header("Idempotency-Key", "remove")
            .header("If-Match", revision).delete(links + "/" + project);
        var removed = remove.get().then().statusCode(204).extract();
        replay.check(remove, "action", "unlink", 204);
        replay.checkReadAccess(remove, "action");
        replay.checkProjectAccess(remove);

        var later = patchAction(action, removed.header("ETag"), "later",
            new ActionPatchRequest("Later", null, null, null, null)).then().statusCode(200).extract();
        patchAction(action, created.header("ETag"), "patch",
            new ActionPatchRequest("Different", null, null, null, null)).then().statusCode(409);
        patchAction(action, created.header("ETag"), "create",
            new ActionPatchRequest("Private", null, null, null, null)).then().statusCode(409);
        create.get().then().statusCode(201).header("Location", created.header("Location"))
            .header("ETag", created.header("ETag")).body(is(created.asString()));
        patch.get().then().statusCode(200).header("ETag", updated.header("ETag")).body(is(updated.asString()));
        add.get().then().statusCode(204).header("ETag", added.header("ETag")).body(is(""));
        remove.get().then().statusCode(204).header("ETag", removed.header("ETag")).body(is(""));
        given().get(action).then().header("ETag", later.header("ETag")).body("title", is("Later"));
        assertEquals(0L, entityManager.createQuery("select count(l) from ActionProjectLink l").getSingleResult());
        assertEquals(6L, entityManager.createQuery("select count(a) from AuditLog a").getSingleResult());
    }

    @InjectMock
    ActorProvider actorProvider;

    @Inject
    EntityManager entityManager;

    @Inject
    ActionService actionService;

    @Inject
    com.fasterxml.jackson.databind.ObjectMapper mapper;

    private Response patchAction(String path, String etag, String key, ActionPatchRequest request) {
        return given().header("Idempotency-Key", key).header("If-Match", etag)
            .contentType(ContentType.JSON).body(request).patch(path);
    }

    private List<String> assertUpdates(String id, int expectedCount) {
        List<?> logs = entityManager.createNativeQuery("""
            select details, actor_id, timestamp from audit_log
            where action = 'UPDATE' and resource = ?1 order by id
            """, Object[].class).setParameter(1, "action/" + id).getResultList();
        assertEquals(expectedCount, logs.size());
        return logs.stream().map(Object[].class::cast).map(log -> {
            assertEquals(ADMIN_ID, log[1]);
            assertNotNull(log[2]);
            return (String) log[0];
        }).toList();
    }

    @Test
    void sharedActionPreservesScheduleAndHistoryWhenPermissionsChange() throws Exception {
        UUID primary = createProject("Primary");
        UUID secondary = createProject("Secondary");
        UUID id = UUID.randomUUID();
        // Seed the historical layout independently of the current entity mapping.
        QuarkusTransaction.requiringNew().run(() -> {
            entityManager.createNativeQuery("""
                insert into actions (id, title, state, revision, owner_id, primary_project_id)
                values (?1, 'Private', 'OPEN', 17, ?2, ?3)
                """).setParameter(1, id).setParameter(2, ADMIN_ID).setParameter(3, primary).executeUpdate();
            entityManager.createNativeQuery("""
                insert into action_planning (action_id, planned_date, timezone, precision, status)
                values (?1, date '2026-03-29', 'Europe/Paris', 'DAY', 'PLANNED')
                """).setParameter(1, id).executeUpdate();
            entityManager.createNativeQuery("""
                insert into action_project_links (action_id, project_id) values (?1, ?2)
                """).setParameter(1, id).setParameter(2, secondary).executeUpdate();
        });
        String path = "/api/v1/actions/" + id;
        var edit = new ActionPatchRequest("Revised", null, ActionState.IN_PROGRESS, null, null);
        Supplier<Response> save = () -> patchAction(path, "17", "shared-save", edit);
        var saved = save.get().then().statusCode(200).header("ETag", is("\"18\""))
            .body("revision", is(18)).body("state", is("IN_PROGRESS"))
            .body("schedule.localDate", is("2026-03-29")).body("schedule.timeZone", is("Europe/Paris"))
            .body("schedule.precision", is("DAY")).body("schedule.state", is("PLANNED"))
            .extract().asString();
        assertEquals(saved, save.get().then().statusCode(200).extract().asString());
        var direct = given().get(path).then().statusCode(200).extract().asString();
        // PostgreSQL returns UTC timestamps rounded to microseconds.
        var expected = (com.fasterxml.jackson.databind.node.ObjectNode) mapper.readTree(saved);
        var persisted = (com.fasterxml.jackson.databind.node.ObjectNode) mapper.readTree(direct);
        var sentAt = java.time.OffsetDateTime.parse(expected.remove("updatedAt").asText());
        var readAt = java.time.OffsetDateTime.parse(persisted.remove("updatedAt").asText());
        org.junit.jupiter.api.Assertions.assertTrue(java.time.Duration.between(sentAt, readAt).abs().toNanos() <= 1000);
        assertEquals(expected, persisted);
        for (var project : List.of(primary, secondary)) {
            var list = given().queryParam("includeLinked", true).get("/api/v1/projects/{id}/actions", project)
                .then().statusCode(200).extract().asString();
            assertEquals(mapper.createArrayNode().add(mapper.readTree(direct)), mapper.readTree(list));
        }

        var target = Access.item("project", secondary, "read").orElseThrow();
        Mockito.doReturn(false).when(authorization).isAuthorized(ADMIN_ACTOR, target, "read");
        given().get("/api/v1/projects/{id}", secondary).then().statusCode(403);
        given().queryParam("includeLinked", true).get("/api/v1/projects/{id}/actions", secondary)
            .then().statusCode(403).body(not(containsString("Revised")));
        save.get().then().statusCode(403).body(not(containsString("Revised")));
        patchAction(path, "18", "new-save", edit).then().statusCode(403);
        assertUpdates(id.toString(), 1);
        assertEquals(List.of("UPDATE"), auditEvents(id.toString()));
    }

    @Test
    void retryAfterLostPatchResponseCommitsOneRevisionAndOneAuditEntry() {
        var created = given().header("Idempotency-Key", "create").contentType(ContentType.JSON)
            .body(new ActionCreateRequest("Initial", null, null, null)).post("/api/v1/actions")
            .then().statusCode(201).extract();
        String id = created.path("id");
        String path = "/api/v1/actions/" + id;
        String originalTag = created.header("ETag");
        int nextRevision = created.jsonPath().getInt("revision") + 1;
        var edit = new ActionPatchRequest("Revised", null, ActionState.IN_PROGRESS, null, null);

        // The client retries without receiving the new revision from the first response.
        patchAction(path, originalTag, "save-action", edit).then().statusCode(200);
        var replay = patchAction(path, originalTag, "save-action", edit).then().statusCode(200)
            .body("id", is(id)).body("revision", is(nextRevision)).extract();

        given().get(path).then().statusCode(200).header("ETag", replay.header("ETag"))
            .body("revision", is(nextRevision)).body("title", is("Revised")).body("state", is("IN_PROGRESS"));
        assertUpdates(id, 1);
    }

    @Test
    void auditOnlyCommittedActionChanges() throws Exception {
        var created = given().header("Idempotency-Key", "create").contentType(ContentType.JSON)
            .body(new ActionCreateRequest("Initial", "secret", null, null)).post("/api/v1/actions")
            .then().statusCode(201).extract();
        String id = created.path("id");
        String path = "/api/v1/actions/" + id;
        String initial = created.header("ETag");
        var first = new ActionPatchRequest("From Beta", null, null, null, null);
        String beta = patchAction(path, initial, "beta", first).then().statusCode(200).extract().header("ETag");
        var second = new ActionPatchRequest("Remote", "private", ActionState.COMPLETED, null, null);
        String current = patchAction(path, beta, "remote", second).then().statusCode(200).extract().header("ETag");

        patchAction(path, beta, "remote", second).then().statusCode(200);
        patchAction(path, beta, "stale", first).then().statusCode(412).header("ETag", current);
        patchAction(path, current, "same", second).then().statusCode(200).header("ETag", current);
        Mockito.when(actorProvider.getCurrentActor()).thenReturn(USER_ACTOR);
        patchAction(path, current, "denied", first).then().statusCode(403);
        Mockito.when(actorProvider.getCurrentActor()).thenReturn(ADMIN_ACTOR);

        QuarkusTransaction.begin();
        try {
            actionService.patchAction(UUID.fromString(id), first, Long.valueOf(current.replace("\"", "")), "rollback", path);
            assertUpdates(id, 3);
        } finally {
            QuarkusTransaction.rollback();
        }
        given().get(path).then().statusCode(200).header("ETag", current).body("title", is("Remote"));
        var logs = assertUpdates(id, 2);
        assertEquals(mapper.readTree("""
            {"title":{"changed":true}}
            """), mapper.readTree(logs.get(0)));
        assertEquals(mapper.readTree("""
            {"title":{"changed":true},"description":{"changed":true},
             "state":{"before":"OPEN","after":"COMPLETED"}}
            """), mapper.readTree(logs.get(1)));
    }

    private static final String ADMIN_ID = "local-admin";
    private static final Actor ADMIN_ACTOR = new Actor(ADMIN_ID, "Admin");
    private static final String USER_ID = "other-user";
    private static final Actor USER_ACTOR = new Actor(USER_ID, "User");

    @BeforeEach
    @jakarta.transaction.Transactional
    void setup() {
        Mockito.when(actorProvider.getCurrentActor()).thenReturn(ADMIN_ACTOR);
        entityManager.createQuery("DELETE FROM ActionProjectLink").executeUpdate();
        entityManager.createQuery("DELETE FROM ActionPlanning").executeUpdate();
        entityManager.createQuery("DELETE FROM Action").executeUpdate();
        entityManager.createQuery("DELETE FROM Project").executeUpdate();
        entityManager.createQuery("DELETE FROM AuditLog").executeUpdate();
        entityManager.createQuery("DELETE FROM IdempotencyKey").executeUpdate();
    }

    @Test
    void testActionLifecycleAndLinks() {
        // 1. Create a Project
        String projectId = given()
            .header("Idempotency-Key", UUID.randomUUID().toString())
            .contentType(ContentType.JSON)
            .body(new ProjectCreateRequest("Project 1", "Desc"))
            .when().post("/api/v1/projects")
            .then().statusCode(201).extract().path("id");

        String otherProjectId = given()
            .header("Idempotency-Key", UUID.randomUUID().toString())
            .contentType(ContentType.JSON)
            .body(new ProjectCreateRequest("Project 2", "Desc"))
            .when().post("/api/v1/projects")
            .then().statusCode(201).extract().path("id");

        // 2. Create Action
        var response = given()
            .header("Idempotency-Key", "ik-1")
            .contentType(ContentType.JSON)
            .body(new ActionCreateRequest("Action 1", "Desc 1", UUID.fromString(projectId), null))
            .when().post("/api/v1/actions")
            .then()
            .statusCode(201)
            .body("title", is("Action 1"))
            .body("state", is("OPEN"))
            .extract();

        String actionId = response.path("id");
        String etag = response.header("ETag").replace("\"", "");

        // 3. Add Secondary Link
        given()
            .pathParam("id", actionId)
            .header("Idempotency-Key", "ik-link-1")
            .header("If-Match", etag)
            .contentType(ContentType.JSON)
            .body(new ActionProjectLinkRequest(UUID.fromString(otherProjectId)))
            .when().post("/api/v1/actions/{id}/project-links")
            .then().statusCode(204);

        // 4. Verify Revision Incremented
        var response2 = given()
            .pathParam("id", actionId)
            .when().get("/api/v1/actions/{id}")
            .then()
            .statusCode(200)
            .body("revision", not(equalTo(Integer.valueOf(etag))))
            .extract();

        String etag2 = response2.header("ETag").replace("\"", "");

        // 5. List actions for project (Primary)
        given()
            .pathParam("projectId", projectId)
            .when().get("/api/v1/projects/{projectId}/actions")
            .then()
            .statusCode(200)
            .body("$.size()", is(1))
            .body("[0].id", is(actionId));

        // 6. List actions for project (Secondary)
        given()
            .pathParam("projectId", otherProjectId)
            .queryParam("includeLinked", "true")
            .when().get("/api/v1/projects/{projectId}/actions")
            .then()
            .statusCode(200)
            .body("$.size()", is(1))
            .body("[0].id", is(actionId));

        // 7. Patch Action (State Transition)
        var response3 = given()
            .pathParam("id", actionId)
            .header("Idempotency-Key", "ik-patch-1")
            .header("If-Match", etag2)
            .contentType(ContentType.JSON)
            .body(new ActionPatchRequest(null, null, ActionState.IN_PROGRESS, null, null))
            .when().patch("/api/v1/actions/{id}")
            .then()
            .statusCode(200)
            .body("state", is("IN_PROGRESS"))
            .body("revision", not(equalTo(Integer.valueOf(etag2))))
            .extract();

        String etag3 = response3.header("ETag").replace("\"", "");

        // 8. Remove Link
        given()
            .pathParam("id", actionId)
            .pathParam("projectId", otherProjectId)
            .header("Idempotency-Key", "ik-unlink-1")
            .header("If-Match", etag3)
            .when().delete("/api/v1/actions/{id}/project-links/{projectId}")
            .then().statusCode(204);

        // 9. Verify Link Removed
        given()
            .pathParam("projectId", otherProjectId)
            .queryParam("includeLinked", "true")
            .when().get("/api/v1/projects/{projectId}/actions")
            .then()
            .statusCode(200)
            .body("$.size()", is(0));

        // 10. Verify Revision Incremented Again
        given()
            .pathParam("id", actionId)
            .when().get("/api/v1/actions/{id}")
            .then()
            .statusCode(200)
            .body("revision", not(equalTo(Integer.valueOf(etag3))));
    }

    @Test
    void testStateTransitions() {
        String actionId = given()
            .header("Idempotency-Key", UUID.randomUUID().toString())
            .contentType(ContentType.JSON)
            .body(new ActionCreateRequest("Action 1", null, null, null))
            .when().post("/api/v1/actions")
            .then().statusCode(201).extract().path("id");

        String etag = given().pathParam("id", actionId).when().get("/api/v1/actions/{id}").then().extract().header("ETag");

        // OPEN -> COMPLETED (Terminal)
        given()
            .pathParam("id", actionId)
            .header("Idempotency-Key", UUID.randomUUID().toString())
            .header("If-Match", etag)
            .contentType(ContentType.JSON)
            .body(new ActionPatchRequest(null, null, ActionState.COMPLETED, null, null))
            .when().patch("/api/v1/actions/{id}")
            .then().statusCode(200).body("state", is("COMPLETED"));

        String etag2 = given().pathParam("id", actionId).when().get("/api/v1/actions/{id}").then().extract().header("ETag");

        // COMPLETED -> OPEN (Forbidden)
        given()
            .pathParam("id", actionId)
            .header("Idempotency-Key", UUID.randomUUID().toString())
            .header("If-Match", etag2)
            .contentType(ContentType.JSON)
            .body(new ActionPatchRequest(null, null, ActionState.OPEN, null, null))
            .when().patch("/api/v1/actions/{id}")
            .then().statusCode(400);
    }
    @Test
    void testActionWithSchedule() throws Exception {
        ActionPlanningDTO schedule = new ActionPlanningDTO(
            java.time.LocalDate.now(),
            "UTC",
            "DAY",
            "OPEN"
        );
        ActionCreateRequest request = new ActionCreateRequest("Scheduled Action", "Desc", null, schedule);

        String actionId = given()
            .header("Idempotency-Key", UUID.randomUUID().toString())
            .contentType(ContentType.JSON)
            .body(request)
            .when().post("/api/v1/actions")
            .then()
            .statusCode(201)
            .body("schedule.localDate", notNullValue())
            .extract().path("id");

        String etag = given()
            .pathParam("id", actionId)
            .when().get("/api/v1/actions/{id}")
            .then()
            .statusCode(200)
            .body("schedule.timeZone", is("UTC")).extract().header("ETag");

        String path = "/api/v1/actions/" + actionId;
        patchAction(path, etag, "same", new ActionPatchRequest(null, null, null, null, schedule))
            .then().statusCode(200).header("ETag", etag);
        assertUpdates(actionId, 0);
        var moved = new ActionPlanningDTO(schedule.localDate(), "Europe/Paris", "DAY", "OPEN");
        patchAction(path, etag, "move", new ActionPatchRequest(null, null, null, null, moved))
            .then().statusCode(200).body("schedule.timeZone", is("Europe/Paris"));
        var logs = assertUpdates(actionId, 1);
        assertEquals(mapper.readTree("""
            {"schedule.timeZone":{"changed":true}}
            """), mapper.readTree(logs.getFirst()));
    }
}
