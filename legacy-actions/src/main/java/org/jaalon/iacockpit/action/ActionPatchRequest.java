package org.jaalon.iacockpit.action;

import jakarta.validation.Valid;
import org.eclipse.microprofile.openapi.annotations.media.Schema;
import org.hibernate.validator.constraints.CodePointLength;
import jakarta.validation.constraints.Pattern;

import java.util.UUID;

public record ActionPatchRequest(
    @Pattern(regexp = "(?s).*\\P{javaWhitespace}.*")
    @CodePointLength(max = 255)
    @Schema(maxLength = 255, pattern = "\\S")
    String title,
    String description,
    ActionState state,
    UUID primaryProjectId,
    @Valid
    ActionPlanningDTO schedule
) {
}
