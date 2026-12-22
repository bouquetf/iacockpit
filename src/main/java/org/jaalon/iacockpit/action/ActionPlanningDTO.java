package org.jaalon.iacockpit.action;

import org.eclipse.microprofile.openapi.annotations.media.Schema;
import org.hibernate.validator.constraints.CodePointLength;

import java.time.LocalDate;

public record ActionPlanningDTO(
    LocalDate localDate,
    @CodePointLength(max = 50)
    @Schema(maxLength = 50)
    String timeZone,
    @CodePointLength(max = 50)
    @Schema(maxLength = 50)
    String precision,
    @CodePointLength(max = 50)
    @Schema(maxLength = 50)
    String state
) {
    public static ActionPlanningDTO from(ActionPlanning planning) {
        if (planning == null) return null;
        return new ActionPlanningDTO(
            planning.plannedDate,
            planning.timezone,
            planning.precision,
            planning.status
        );
    }
}
