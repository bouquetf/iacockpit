package org.jaalon.iacockpit.project;

import com.fasterxml.jackson.annotation.JsonInclude;
import org.eclipse.microprofile.openapi.annotations.media.Schema;
import org.hibernate.validator.constraints.CodePointLength;
import jakarta.validation.constraints.Pattern;

public record ProjectPatchRequest(
    @Pattern(regexp = "(?s).*\\P{javaWhitespace}.*")
    @CodePointLength(max = 255)
    @Schema(maxLength = 255, pattern = "\\S")
    String name,
    String description,
    ProjectStatus status,
    @JsonInclude(JsonInclude.Include.NON_NULL)
    @jakarta.validation.constraints.Pattern(regexp = "[0-9a-f]{40}")
    String profileRevision
) {
    public ProjectPatchRequest(String name, String description, ProjectStatus status) {
        this(name, description, status, null);
    }

    // Keep the historical representation for replay of pre-profile commands.
    @Override
    public String toString() {
        return "ProjectPatchRequest[name=" + name + ", description=" + description + ", status=" + status
            + (profileRevision == null ? "" : ", profileRevision=" + profileRevision) + "]";
    }
}
