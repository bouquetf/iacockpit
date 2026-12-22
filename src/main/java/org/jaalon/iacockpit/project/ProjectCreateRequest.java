package org.jaalon.iacockpit.project;

import org.eclipse.microprofile.openapi.annotations.media.Schema;
import org.hibernate.validator.constraints.CodePointLength;

import jakarta.validation.constraints.NotBlank;

public record ProjectCreateRequest(
    @NotBlank
    @CodePointLength(max = 255)
    @Schema(maxLength = 255, required = true)
    String name,
    String description
) {
}
