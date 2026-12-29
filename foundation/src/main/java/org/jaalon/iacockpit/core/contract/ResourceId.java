package org.jaalon.iacockpit.core.contract;

import java.util.Objects;
import java.util.UUID;

public record ResourceId(Kind kind, UUID id) {
    public enum Kind { PROJECT, ACTION, MODEL_DRAFT }

    public ResourceId {
        Objects.requireNonNull(kind);
        Objects.requireNonNull(id);
    }
}
