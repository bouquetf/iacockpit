package org.jaalon.iacockpit.project;

import com.fasterxml.jackson.annotation.JsonInclude;
import org.eclipse.microprofile.openapi.annotations.media.Schema;
import org.hibernate.validator.constraints.CodePointLength;

import jakarta.validation.constraints.NotBlank;

public record ProjectCreateRequest(
    @NotBlank
    @CodePointLength(max = 255)
    @Schema(maxLength = 255, required = true)
    String name,
    String description,
    @JsonInclude(JsonInclude.Include.NON_NULL)
    @jakarta.validation.constraints.Pattern(regexp = "[0-9a-f]{40}")
    String profileRevision
) {
    public ProjectCreateRequest(String name, String description) {
        this(name, description, null);
    }

    // Keep the historical representation for replay of pre-profile commands.
    @Override
    public String toString() {
        return "ProjectCreateRequest[name=" + name + ", description=" + description
            + (profileRevision == null ? "" : ", profileRevision=" + profileRevision) + "]";
    }
}
