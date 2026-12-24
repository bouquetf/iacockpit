package org.jaalon.iacockpit.core.contract;

import java.util.Objects;
import java.util.UUID;

public record ProjectRef(UUID id, Revision revision) {
    public ProjectRef {
        Objects.requireNonNull(id);
        Objects.requireNonNull(revision);
    }
}
