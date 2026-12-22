package org.jaalon.iacockpit.action;

import jakarta.validation.constraints.NotNull;
import java.util.UUID;

public record ActionProjectLinkRequest(
    @NotNull UUID projectId
) {
}
