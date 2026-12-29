package org.jaalon.iacockpit.core.exception;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.util.List;
import org.eclipse.microprofile.openapi.annotations.media.Schema;

@Schema(requiredProperties = {"type", "title", "status", "detail"})
public record InputProblem(String type, String title, int status, String detail,
                           @JsonInclude(JsonInclude.Include.NON_NULL) List<FieldError> errors) {
    @Schema(requiredProperties = {"path", "message"})
    public record FieldError(String path, String message) {}

    public InputProblem(String type, String title, int status, String detail) {
        this(type, title, status, detail, null);
    }

    public static InputProblem invalidFields(List<FieldError> errors) {
        return new InputProblem(INVALID.type, INVALID.title, INVALID.status, INVALID.detail, List.copyOf(errors));
    }

    static final InputProblem INVALID = new InputProblem(
        "https://iacockpit.jaalon.org/errors/invalid-request", "Invalid request", 400,
        "Check the request fields, headers and state transition.");
}
