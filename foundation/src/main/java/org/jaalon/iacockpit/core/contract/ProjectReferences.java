package org.jaalon.iacockpit.core.contract;

import java.util.UUID;

@FunctionalInterface
public interface ProjectReferences {
    /** Returns the current visible project reference or fails without revealing its existence. */
    ProjectRef requireAccessible(UUID id);
}
