package org.jaalon.iacockpit.project;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ProjectStatusTest {

    @Test
    void testTransitions() {
        assertTrue(ProjectStatus.INCUBATION.canTransitionTo(ProjectStatus.ACTIVE));
        assertTrue(ProjectStatus.INCUBATION.canTransitionTo(ProjectStatus.CLOSED));
        assertFalse(ProjectStatus.INCUBATION.canTransitionTo(ProjectStatus.PAUSED));

        assertTrue(ProjectStatus.ACTIVE.canTransitionTo(ProjectStatus.PAUSED));
        assertTrue(ProjectStatus.ACTIVE.canTransitionTo(ProjectStatus.CLOSED));
        assertFalse(ProjectStatus.ACTIVE.canTransitionTo(ProjectStatus.INCUBATION));

        assertTrue(ProjectStatus.PAUSED.canTransitionTo(ProjectStatus.ACTIVE));
        assertTrue(ProjectStatus.PAUSED.canTransitionTo(ProjectStatus.CLOSED));
        assertFalse(ProjectStatus.PAUSED.canTransitionTo(ProjectStatus.INCUBATION));

        assertFalse(ProjectStatus.CLOSED.canTransitionTo(ProjectStatus.ACTIVE));
        assertFalse(ProjectStatus.CLOSED.canTransitionTo(ProjectStatus.PAUSED));
        assertFalse(ProjectStatus.CLOSED.canTransitionTo(ProjectStatus.INCUBATION));
        assertFalse(ProjectStatus.CLOSED.canTransitionTo(ProjectStatus.CLOSED));
    }
}
