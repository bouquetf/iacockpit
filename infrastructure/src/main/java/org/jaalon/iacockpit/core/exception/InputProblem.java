package org.jaalon.iacockpit.core.exception;

import org.eclipse.microprofile.openapi.annotations.media.Schema;

@Schema(requiredProperties = {"type", "title", "status", "detail"})
public record InputProblem(String type, String title, int status, String detail) {
    static final InputProblem INVALID = new InputProblem(
        "https://iacockpit.jaalon.org/errors/invalid-request", "Invalid request", 400,
        "Check the request fields, headers and state transition.");
}
