package org.jaalon.iacockpit.project;

import org.eclipse.microprofile.openapi.annotations.media.Schema;
import org.hibernate.validator.constraints.CodePointLength;
import jakarta.validation.constraints.Pattern;

public record ProjectPatchRequest(
    @Pattern(regexp = "(?s).*\\P{javaWhitespace}.*")
    @CodePointLength(max = 255)
    @Schema(maxLength = 255, pattern = "\\S")
    String name,
    String description,
    ProjectStatus status
) {
}
