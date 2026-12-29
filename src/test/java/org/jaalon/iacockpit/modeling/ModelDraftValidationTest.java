package org.jaalon.iacockpit.modeling;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.jaalon.iacockpit.core.exception.InputProblem.FieldError;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class ModelDraftValidationTest {
    private final ObjectMapper mapper = new ObjectMapper();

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
