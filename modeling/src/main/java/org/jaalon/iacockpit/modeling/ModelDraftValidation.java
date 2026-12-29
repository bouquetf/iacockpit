package org.jaalon.iacockpit.modeling;

import com.fasterxml.jackson.databind.JsonNode;
import org.jaalon.iacockpit.core.exception.InputProblem.FieldError;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;

final class ModelDraftValidation {
    private ModelDraftValidation() {}

    // Inspect the JSON before binding so Jackson cannot coerce strings to booleans or numbers to labels.
    static List<FieldError> errors(JsonNode request) {
        List<FieldError> errors = new ArrayList<>();
        if (request == null || !request.isObject()) {
            return List.of(new FieldError("$", "Expected a draft object."));
        }
        checkLabel(request.path("name"), "name", null, errors);
        var types = request.path("types");
        if (!nonEmptyArray(types, "types", errors)) return errors;
        var names = new TreeSet<>(String.CASE_INSENSITIVE_ORDER);
        for (int i = 0; i < types.size(); i++) {
            var type = types.get(i);
            String path = "types[" + i + "]";
            checkLabel(type.path("name"), path + ".name", names, errors);
            checkProperties(type.path("properties"), path + ".properties", errors);
        }
        return errors;
    }

    private static void checkProperties(JsonNode properties, String path, List<FieldError> errors) {
        if (!nonEmptyArray(properties, path, errors)) return;
        var names = new TreeSet<>(String.CASE_INSENSITIVE_ORDER);
        for (int i = 0; i < properties.size(); i++) {
            var property = properties.get(i);
            String field = path + "[" + i + "]";
            checkLabel(property.path("name"), field + ".name", names, errors);
            if (!property.path("required").isBoolean()) {
                errors.add(new FieldError(field + ".required", "Expected a boolean."));
            }
            switch (property.path("kind").asText()) {
                case "choice" -> checkOptions(property.path("options"), field + ".options", errors);
                case "text", "number", "date" -> {
                    if (property.has("options")) {
                        errors.add(new FieldError(field + ".options", "Only choice properties accept options."));
                    }
                }
                default -> errors.add(new FieldError(field + ".kind", "Expected text, number, date or choice."));
            }
        }
    }

    private static void checkOptions(JsonNode options, String path, List<FieldError> errors) {
        if (!nonEmptyArray(options, path, errors)) return;
        var names = new TreeSet<>(String.CASE_INSENSITIVE_ORDER);
        for (int i = 0; i < options.size(); i++) {
            checkLabel(options.get(i), path + "[" + i + "]", names, errors);
        }
    }

    private static boolean nonEmptyArray(JsonNode values, String path, List<FieldError> errors) {
        if (values.isArray() && !values.isEmpty()) return true;
        errors.add(new FieldError(path, "Expected a non-empty array."));
        return false;
    }

    private static void checkLabel(JsonNode value, String path, Set<String> names, List<FieldError> errors) {
        if (!value.isTextual() || value.asText().isBlank() || value.asText().indexOf(0) >= 0) {
            errors.add(new FieldError(path, "Expected a non-blank label without null characters."));
        } else if (names != null && !names.add(value.asText().strip())) {
            errors.add(new FieldError(path, "Duplicate label."));
        }
    }
}
