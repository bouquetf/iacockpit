package org.jaalon.iacockpit.action;

import jakarta.validation.Valid;
import org.eclipse.microprofile.openapi.annotations.media.Schema;
import org.hibernate.validator.constraints.CodePointLength;
import jakarta.validation.constraints.NotBlank;

import java.util.UUID;

public record ActionCreateRequest(
    @NotBlank
    @CodePointLength(max = 255)
    @Schema(maxLength = 255, required = true)
    String title,
    String description,
    UUID primaryProjectId,
    @Valid
    ActionPlanningDTO schedule
) {
}
