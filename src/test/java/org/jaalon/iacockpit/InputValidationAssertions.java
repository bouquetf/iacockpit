package org.jaalon.iacockpit;

import com.fasterxml.jackson.databind.JsonNode;
import io.restassured.http.ContentType;
import io.restassured.response.Response;
import io.restassured.specification.RequestSpecification;
import jakarta.persistence.EntityManager;
import java.util.Map;
import java.util.List;
import java.util.Set;
import java.util.function.Supplier;
import java.util.function.Function;

import static io.restassured.RestAssured.given;
import static org.hamcrest.CoreMatchers.is;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

public final class InputValidationAssertions {
    private InputValidationAssertions() {}

    public static void assertIfMatch(JsonNode operation) {
        var matches = operation.required("parameters").valueStream()
            .filter(p -> p.path("name").asText().equals("If-Match")).toList();
        assertEquals(1, matches.size());
        var parameter = matches.getFirst();
        assertEquals("header", parameter.path("in").asText());
        assertEquals("string", parameter.at("/schema/type").asText());
        assertEquals(Boolean.TRUE, parameter.path("required").booleanValue());
        operation.required("responses").required("428");
        operation.required("responses").required("412");
    }

    public static void checkIfMatch(EntityManager em, String url, String field,
                                    Function<RequestSpecification, Response> command,
                                    Runnable checkLinks) {
        // Advance the revision so the stale command still targets a valid link or edit.
        String stale = given().get(url).then().statusCode(200).extract().header("ETag");
        given().header("Idempotency-Key", "advance").header("If-Match", stale)
            .contentType(ContentType.JSON).body(Map.of("description", "updated"))
            .patch(url).then().statusCode(200);
        var before = given().get(url).then().statusCode(200).extract();
        String current = before.header("ETag");
        int revision = before.path("revision");
        long writes = em.createQuery("select count(a) from AuditLog a", Long.class).getSingleResult();
        Supplier<RequestSpecification> retry = () -> given().header("Idempotency-Key", "modify");
        command.apply(retry.get()).then().statusCode(428);
        assertUnchanged(em, url, current, before.asString(), writes);
        checkLinks.run();
        command.apply(given().header("Idempotency-Key", "stale").header("If-Match", stale))
            .then().statusCode(412);
        assertUnchanged(em, url, current, before.asString(), writes);
        checkLinks.run();

        Supplier<Response> submit = () -> command.apply(retry.get().header("If-Match", current));
        String next = "\"" + (revision + 1) + "\"";
        var saved = submit.get().then().header("ETag", next);
        if (field == null) {
            saved.statusCode(204).body(is(""));
        } else {
            saved.statusCode(200).contentType(ContentType.JSON).body(field, is("edited"))
                .body("revision", is(revision + 1)).body("id", is(before.<String>path("id")));
        }
        var after = given().get(url).then().statusCode(200).header("ETag", next)
            .body("revision", is(revision + 1)).extract();
        submit.get().then().statusCode(saved.extract().statusCode()).header("ETag", next)
            .body(is(saved.extract().asString()));
        assertUnchanged(em, url, next, after.asString(), writes + 1);
    }

    private static void assertUnchanged(EntityManager em, String url, String tag, String body, long writes) {
        given().get(url).then().statusCode(200).header("ETag", tag).body(is(body));
        assertCounts(em, "Project", 2, writes);
        assertEquals(1L, em.createQuery("select count(a) from Action a").getSingleResult());
    }

    public static void check(EntityManager em, String entity, String field, boolean patch, String invalid) {
        String path = "/api/v1/" + entity.toLowerCase(java.util.Locale.ROOT) + "s";
        Response original = patch ? given().contentType(ContentType.JSON).header("Idempotency-Key", "initial")
            .body(Map.of(field, "original")).post(path).then().statusCode(201).extract().response() : null;
        String key = invalid.equals("key") ? "k".repeat(255) : "retry";
        String value = switch (invalid) {
            case "key" -> "updated";
            case "blank" -> "🚀".repeat(255);
            default -> "x".repeat(255);
        };
        Map<String, String> rejected = switch (invalid) {
            case "missing" -> Map.of();
            case "blank" -> Map.of(field, " ");
            case "key" -> Map.of(field, value);
            default -> Map.of(field, value + "x");
        };
        assertProblem(send(path, original, invalid.equals("key") ? key + "k" : key, rejected));
        assertCounts(em, entity, patch ? 1 : 0, patch ? 1 : 0);
        if (patch) {
            given().get(original.header("Location")).then().statusCode(200)
                .header("ETag", original.header("ETag")).body(field, is("original"));
        }

        Supplier<Response> retry = () -> send(path, original, key, Map.of(field, value));
        int status = patch ? 200 : 201;
        Response saved = retry.get().then().statusCode(status).body(field, is(value)).extract().response();
        retry.get().then().statusCode(status).header("ETag", saved.header("ETag")).body(is(saved.asString()));
        assertCounts(em, entity, 1, patch ? 2 : 1);
        if (patch) {
            given().contentType(ContentType.JSON).header("Idempotency-Key", "description")
                .header("If-Match", saved.header("ETag")).body(Map.of("description", "other"))
                .patch(original.header("Location")).then().statusCode(200).body(field, is(value));
        }
    }

    private static void assertProblem(Response response) {
        response.then().statusCode(400).contentType("application/problem+json");
        assertEquals(Map.of(
            "type", "https://iacockpit.jaalon.org/errors/invalid-request",
            "title", "Invalid request",
            "status", 400,
            "detail", "Check the request fields, headers and state transition."
        ), response.jsonPath().getMap(""));
    }

    private static void assertObjectFields(JsonNode object, Set<String> declared, Set<String> required) {
        assertEquals("object", object.path("type").asText());
        assertEquals(declared, object.required("properties").properties().stream()
            .map(Map.Entry::getKey).collect(java.util.stream.Collectors.toSet()));
        var names = object.required("required");
        assertTrue(names.isArray());
        assertEquals(required.size(), names.size());
        assertEquals(required, names.valueStream().map(JsonNode::asText)
            .collect(java.util.stream.Collectors.toSet()));
    }

    public static void assertProblemContract(JsonNode schema, String resource) {
        var problem = schema.at("/components/schemas/InputProblem");
        var fields = Set.of("type", "title", "status", "detail");
        assertObjectFields(problem, Set.of("type", "title", "status", "detail", "errors"), fields);
        for (String field : fields) {
            assertEquals(field.equals("status") ? "integer" : "string",
                problem.at("/properties/" + field + "/type").asText());
        }
        var errors = problem.at("/properties/errors");
        assertEquals("array", errors.path("type").asText());
        assertEquals("#/components/schemas/FieldError", errors.at("/items/$ref").asText());
        var fieldError = schema.at("/components/schemas/FieldError");
        var errorFields = Set.of("path", "message");
        assertObjectFields(fieldError, errorFields, errorFields);
        for (String field : errorFields) {
            assertEquals("string", fieldError.at("/properties/" + field + "/type").asText());
        }

        var paths = schema.required("paths");
        var post = paths.required(resource).at("/post/responses");
        var patch = paths.required(resource + "/{id}").at("/patch/responses");
        for (var operation : List.of(post, patch)) {
            assertEquals("#/components/schemas/InputProblem",
                operation.at("/400/content/application~1problem+json/schema/$ref").asText());
            operation.required("409");
            operation.required("403");
            operation.required("404");
        }
        patch.required("412");
        patch.required("428");
    }

    public static void checkTerminalState(EntityManager em, String entity, String field,
                                          String state, String terminal, String forbidden) {
        String path = "/api/v1/" + entity.toLowerCase(java.util.Locale.ROOT) + "s";
        Response created = send(path, null, "create", Map.of(field, "original"));
        created.then().statusCode(201);
        Response closed = send(path, created, "close", Map.of(state, terminal));
        closed.then().statusCode(200).body(state, is(terminal)).body("revision", is(1));
        String url = created.header("Location");
        String tag = closed.header("ETag");
        var rename = Map.of(field, "corrected");
        given().contentType(ContentType.JSON).header("Idempotency-Key", "edit").body(rename)
            .patch(url).then().statusCode(428);
        send(path, created, "edit", rename).then().statusCode(412);
        assertProblem(given().contentType(ContentType.JSON).header("Idempotency-Key", "edit")
            .header("If-Match", tag).body(Map.of(field, "private", state, forbidden)).patch(url));
        given().get(url).then().statusCode(200).header("ETag", tag)
            .body(field, is("original")).body(state, is(terminal)).body("revision", is(1));
        assertCounts(em, entity, 1, 2);

        Supplier<Response> retry = () -> given().contentType(ContentType.JSON).header("Idempotency-Key", "edit")
            .header("If-Match", tag).body(rename).patch(url);
        Response saved = retry.get();
        saved.then().statusCode(200).body(field, is("corrected")).body("revision", is(2));
        retry.get().then().statusCode(200).header("ETag", saved.header("ETag")).body(is(saved.asString()));
        given().contentType(ContentType.JSON).header("Idempotency-Key", "edit")
            .header("If-Match", saved.header("ETag")).body(Map.of(field, "different")).patch(url)
            .then().statusCode(409);
        given().get(url).then().statusCode(200).header("ETag", saved.header("ETag"))
            .body(field, is("corrected")).body(state, is(terminal)).body("revision", is(2));
        assertCounts(em, entity, 1, 3);
    }

    private static Response send(String path, Response original, String key, Map<String, String> body) {
        var request = given().contentType(ContentType.JSON).header("Idempotency-Key", key).body(body);
        return original == null ? request.post(path)
            : request.header("If-Match", original.header("ETag")).patch(original.header("Location"));
    }

    public static void assertCounts(EntityManager em, String entity, long rows, long writes) {
        var count = switch (entity) {
            case "Project" -> em.createQuery("select count(e) from Project e", Long.class);
            case "Action" -> em.createQuery("select count(e) from Action e", Long.class);
            case "ActionProjectLink" -> em.createQuery("select count(e) from ActionProjectLink e", Long.class);
            default -> throw new IllegalArgumentException("Unexpected entity: " + entity);
        };
        assertEquals(rows, count.getSingleResult());
        assertEquals(writes, em.createQuery("select count(k) from IdempotencyKey k").getSingleResult());
        assertEquals(writes, em.createQuery("select count(a) from AuditLog a").getSingleResult());
    }
}
