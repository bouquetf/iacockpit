package org.jaalon.iacockpit.action;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ActionStateTest {

    @Test
    void historicalStateNamesRemainStable() {
        assertArrayEquals(new String[]{"OPEN", "IN_PROGRESS", "COMPLETED", "CANCELLED"},
            java.util.Arrays.stream(ActionState.values()).map(Enum::name).toArray(String[]::new));
    }

    @Test
    void testTransitionsFromOpen() {
        assertTrue(ActionState.OPEN.canTransitionTo(ActionState.IN_PROGRESS));
        assertTrue(ActionState.OPEN.canTransitionTo(ActionState.COMPLETED));
        assertTrue(ActionState.OPEN.canTransitionTo(ActionState.CANCELLED));
        assertTrue(ActionState.OPEN.canTransitionTo(ActionState.OPEN));
    }

    @Test
    void testTransitionsFromInProgress() {
        assertTrue(ActionState.IN_PROGRESS.canTransitionTo(ActionState.OPEN));
        assertTrue(ActionState.IN_PROGRESS.canTransitionTo(ActionState.COMPLETED));
        assertTrue(ActionState.IN_PROGRESS.canTransitionTo(ActionState.CANCELLED));
        assertTrue(ActionState.IN_PROGRESS.canTransitionTo(ActionState.IN_PROGRESS));
    }

    @Test
    void testTransitionsFromCompletedIsTerminal() {
        assertFalse(ActionState.COMPLETED.canTransitionTo(ActionState.OPEN));
        assertFalse(ActionState.COMPLETED.canTransitionTo(ActionState.IN_PROGRESS));
        assertFalse(ActionState.COMPLETED.canTransitionTo(ActionState.CANCELLED));
        assertTrue(ActionState.COMPLETED.canTransitionTo(ActionState.COMPLETED));
    }

    @Test
    void testTransitionsFromCancelledIsTerminal() {
        assertFalse(ActionState.CANCELLED.canTransitionTo(ActionState.OPEN));
        assertFalse(ActionState.CANCELLED.canTransitionTo(ActionState.IN_PROGRESS));
        assertFalse(ActionState.CANCELLED.canTransitionTo(ActionState.COMPLETED));
        assertTrue(ActionState.CANCELLED.canTransitionTo(ActionState.CANCELLED));
    }
}
