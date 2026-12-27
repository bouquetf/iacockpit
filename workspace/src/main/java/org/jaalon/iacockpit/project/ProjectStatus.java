package org.jaalon.iacockpit.project;

public enum ProjectStatus {
    INCUBATION,
    ACTIVE,
    PAUSED,
    CLOSED;

    public boolean canTransitionTo(ProjectStatus next) {
        return switch (this) {
            case INCUBATION, PAUSED -> next == ACTIVE || next == CLOSED;
            case ACTIVE -> next == PAUSED || next == CLOSED;
            case CLOSED -> false;
        };
    }
}
