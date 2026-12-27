package org.jaalon.iacockpit.action;

public enum ActionState {
    OPEN,
    IN_PROGRESS,
    COMPLETED,
    CANCELLED;

    public boolean canTransitionTo(ActionState target) {
        if (this == target) return true;
        return switch (this) {
            case OPEN -> target == IN_PROGRESS || target == COMPLETED || target == CANCELLED;
            case IN_PROGRESS -> target == OPEN || target == COMPLETED || target == CANCELLED;
            case COMPLETED, CANCELLED -> false;
        };
    }
}
