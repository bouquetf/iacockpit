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
        if (request.has("relations")) checkRelations(request.get("relations"), names, errors);
        return errors;
    }

    private static void checkRelations(JsonNode relations, Set<String> types, List<FieldError> errors) {
        if (!array(relations, "relations", errors)) return;
        var names = new TreeSet<>(String.CASE_INSENSITIVE_ORDER);
        for (int i = 0; i < relations.size(); i++) {
            var relation = relations.get(i);
            String path = "relations[" + i + "]";
            checkLabel(relation.path("name"), path + ".name", names, errors);
            for (String end : List.of("source", "target")) {
                var name = relation.path(end);
                if (!name.isTextual() || !types.contains(name.asText().strip())) {
                    errors.add(new FieldError(path + "." + end, "Expected a type name from this draft."));
                }
            }
            Integer min = bound(relation.path("min"), path + ".min", errors);
            Integer max = relation.has("max") ? bound(relation.get("max"), path + ".max", errors) : null;
            if (min != null && max != null && max < min) {
                errors.add(new FieldError(path + ".max", "Maximum must be at least the minimum."));
                continue;
            }
            if (relation.has("examples")) {
                checkExamples(relation.get("examples"), path + ".examples", min, max, errors);
            }
        }
    }

    private static Integer bound(JsonNode value, String path, List<FieldError> errors) {
        if (value.isIntegralNumber() && value.canConvertToInt() && value.intValue() >= 0) return value.intValue();
        errors.add(new FieldError(path, "Expected an integer between 0 and 2147483647."));
        return null;
    }

    private static void checkExamples(JsonNode examples, String path, Integer min, Integer max, List<FieldError> errors) {
        if (!array(examples, path, errors)) return;
        var sources = new TreeSet<>(String.CASE_INSENSITIVE_ORDER);
        for (int i = 0; i < examples.size(); i++) {
            var example = examples.get(i);
            String field = path + "[" + i + "]";
            checkLabel(example.path("source"), field + ".source", sources, errors);
            var targets = example.path("targets");
            String targetPath = field + ".targets";
            if (!array(targets, targetPath, errors)) continue;
            checkLabels(targets, targetPath, errors);
            if (min != null && targets.size() < min) {
                errors.add(new FieldError(targetPath, "Target count must be at least " + min + "."));
            } else if (max != null && targets.size() > max) {
                errors.add(new FieldError(targetPath, "Target count must be at most " + max + "."));
            }
        }
    }

    private static boolean array(JsonNode values, String path, List<FieldError> errors) {
        if (values.isArray()) return true;
        errors.add(new FieldError(path, "Expected an array."));
        return false;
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
        checkLabels(options, path, errors);
    }

    private static void checkLabels(JsonNode labels, String path, List<FieldError> errors) {
        var names = new TreeSet<>(String.CASE_INSENSITIVE_ORDER);
        for (int i = 0; i < labels.size(); i++) {
            checkLabel(labels.get(i), path + "[" + i + "]", names, errors);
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
