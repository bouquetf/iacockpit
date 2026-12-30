package org.jaalon.iacockpit.modeling;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import org.jaalon.iacockpit.core.exception.InputProblem.FieldError;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.List;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class ModelDraftValidationTest {
    private final ObjectMapper mapper = new ObjectMapper();

    private static final String REQUEST = """
        {"name":"Inventory","types":[
          {"name":" Piece ","properties":[{"name":"Title","kind":"text","required":true}]},
          {"name":"Loan","properties":[{"name":"Starts","kind":"date","required":true}]}],
          "relations":[{"name":" Loans ","source":"piece","target":" LOAN ","min":2,"max":2,
            "examples":[{"source":" A","targets":["First ","Second"]}]}]}
        """;

    @Test
    void resolvesBothEndsLocallyAndAcceptsInclusiveBounds() throws Exception {
        var request = mapper.readTree(REQUEST);
        assertTrue(ModelDraftValidation.errors(request).isEmpty());
        var draft = ModelDraft.create(UUID.randomUUID(), mapper.treeToValue(request, ModelDraftRequest.class));
        var relation = draft.relations().getFirst();
        assertEquals("Loans", relation.name());
        assertEquals(draft.types().getFirst().id(), relation.sourceTypeId());
        assertEquals(draft.types().getLast().id(), relation.targetTypeId());
        assertEquals(List.of(new RelationExample("A", List.of("First", "Second"))), relation.examples());
    }

    @Test
    void allowsZeroTargetsAndOmittedUpperLimitOrExamples() throws Exception {
        var request = mapper.readTree(REQUEST.replace("\"min\":2,\"max\":2", "\"min\":0,\"max\":0")
            .replace("[\"First \",\"Second\"]", "[]"));
        assertTrue(ModelDraftValidation.errors(request).isEmpty());
        var relations = (ArrayNode) request.get("relations");
        relations.addObject().put("name", "Other").put("source", "Loan").put("target", "Piece")
            .put("min", Integer.MAX_VALUE);
        assertTrue(ModelDraftValidation.errors(request).isEmpty());
        var draft = ModelDraft.create(UUID.randomUUID(), mapper.treeToValue(request, ModelDraftRequest.class));
        var stored = mapper.valueToTree(draft).at("/relations/1");
        assertFalse(stored.has("max"));
        assertFalse(stored.has("examples"));
        assertEquals(Integer.MAX_VALUE, stored.required("min").intValue());
    }

    @ParameterizedTest
    @ValueSource(strings = {"null", "true", "\"2\"", "2.0", "2.1", "[]", "{}", "-1", "2147483648"})
    void requiresNonNegativeInt32BoundsWithoutCoercion(String value) throws Exception {
        var request = mapper.readTree(REQUEST.replace(":2", ":" + value));
        assertEquals(List.of("relations[0].min", "relations[0].max"),
            ModelDraftValidation.errors(request).stream().map(FieldError::path).toList());
    }

    @Test
    void reportsMissingEndpointsAndContradictoryOrMissingBounds() throws Exception {
        var request = mapper.readTree(REQUEST);
        var relations = (ArrayNode) request.get("relations");
        relations.addObject().put("name", "loans").put("source", 1).put("target", "Unknown")
            .put("min", 2).put("max", 1);
        relations.addObject().put("name", "Other");
        assertEquals(List.of("relations[1].name", "relations[1].source", "relations[1].target",
            "relations[1].max", "relations[2].source", "relations[2].target", "relations[2].min"),
            ModelDraftValidation.errors(request).stream().map(FieldError::path).toList());
    }

    @Test
    void locatesEachInvalidExampleAndCountsTargetsPerSource() throws Exception {
        var request = mapper.readTree(REQUEST);
        var examples = (ArrayNode) request.at("/relations/0/examples");
        examples.addObject().put("source", "a ").putArray("targets").add("One").add(" ONE ");
        examples.addObject().put("source", "B").putArray("targets");
        examples.addObject().put("source", 1).putArray("targets").add(false).add(" ").add("Third");
        String path = "relations[0].examples";
        assertEquals(List.of(path + "[1].source", path + "[1].targets[1]", path + "[2].targets",
            path + "[3].source", path + "[3].targets[0]", path + "[3].targets[1]", path + "[3].targets"),
            ModelDraftValidation.errors(request).stream().map(FieldError::path).toList());
    }

    @ParameterizedTest
    @CsvSource({"relations,relations", "examples,relations[0].examples", "targets,relations[0].examples[0].targets"})
    void rejectsNonArraysBeforeBinding(String field, String path) throws Exception {
        for (String invalid : List.of("null", "{}", "42", "\"label\"")) {
            var request = mapper.readTree(REQUEST);
            var parent = (ObjectNode) request.findParent(field);
            parent.set(field, mapper.readTree(invalid));
            assertEquals(List.of(path), ModelDraftValidation.errors(request).stream().map(FieldError::path).toList());
        }
    }

    @Test
    void acceptsAllKindsAndScopesNamesToEachType() throws Exception {
        var request = mapper.readTree("""
            {"name":"Inventory","types":[
              {"name":"Piece","properties":[
                {"name":"Title","kind":"text","required":true},
                {"name":"Weight","kind":"number","required":false}]},
              {"name":"Loan","properties":[
                {"name":"Title","kind":"date","required":true},
                {"name":"Status","kind":"choice","required":false,"options":["A","B"]}]}]}
            """);
        assertTrue(ModelDraftValidation.errors(request).isEmpty());
    }

    @Test
    void reportsAllDuplicateLabelsAndIncompatibleFieldsInInputOrder() throws Exception {
        var request = mapper.readTree("""
            {"name":" ","types":[
              {"name":"Piece","properties":[
                {"name":"Title","kind":"text","required":true,"options":[]},
                {"name":" tiTle ","kind":"number","required":"false","options":["A"]},
                {"name":"Age","kind":"date","options":null},
                {"name":"State","kind":"choice","required":false,"options":[" Open ","open"," ",3]},
                {"name":" ","kind":"choice","required":true},
                {"name":"Shade","kind":"choice","required":true,"options":[]},
                {"name":"Event","kind":"custom","required":true}]},
              {"name":" piece ","properties":[]}]}
            """);
        assertEquals(List.of("name", "types[0].properties[0].options",
            "types[0].properties[1].name", "types[0].properties[1].required", "types[0].properties[1].options",
            "types[0].properties[2].required", "types[0].properties[2].options",
            "types[0].properties[3].options[1]", "types[0].properties[3].options[2]",
            "types[0].properties[3].options[3]", "types[0].properties[4].name",
            "types[0].properties[4].options", "types[0].properties[5].options", "types[0].properties[6].kind",
            "types[1].name", "types[1].properties"),
            ModelDraftValidation.errors(request).stream().map(FieldError::path).toList());
    }

    @ParameterizedTest
    @CsvSource({"null,$", "[],$", "'{\"name\":\"Draft\"}',types", "'{\"name\":\"Draft\",\"types\":[]}',types"})
    void rejectsMissingOrEmptyDefinitions(String json, String path) throws Exception {
        assertEquals(path, ModelDraftValidation.errors(mapper.readTree(json)).getFirst().path());
    }
}
