package org.jaalon.iacockpit.project;

import jakarta.validation.constraints.NotBlank;
import java.time.OffsetDateTime;
import java.util.UUID;

public record ProjectDTO(
    UUID id,
    @NotBlank String name,
    String description,
    ProjectStatus status,
    Long revision,
    String ownerId,
    OffsetDateTime createdAt,
    OffsetDateTime updatedAt,
    ProjectProfile profile
) {
    public static ProjectDTO from(Project project) {
        return new ProjectDTO(
            project.id,
            project.name,
            project.description,
            project.status,
            project.revision,
            project.ownerId,
            project.createdAt,
            project.updatedAt,
            project.profile
        );
    }
}
