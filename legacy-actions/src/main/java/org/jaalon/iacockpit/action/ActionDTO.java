package org.jaalon.iacockpit.action;

import java.time.OffsetDateTime;
import java.util.UUID;

public record ActionDTO(
    UUID id,
    String title,
    String description,
    ActionState state,
    UUID primaryProjectId,
    Long revision,
    OffsetDateTime createdAt,
    OffsetDateTime updatedAt,
    ActionPlanningDTO schedule
) {
    public static ActionDTO from(Action action) {
        return new ActionDTO(
            action.id,
            action.title,
            action.description,
            action.state,
            action.primaryProjectId,
            action.revision,
            action.createdAt,
            action.updatedAt,
            ActionPlanningDTO.from(action.planning)
        );
    }
}
