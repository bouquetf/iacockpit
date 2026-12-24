package org.jaalon.iacockpit.gateway;

import org.jaalon.iacockpit.core.contract.ProjectRef;
import org.jaalon.iacockpit.core.contract.ResourceId;
import org.jaalon.iacockpit.core.contract.ResourceId.Kind;
import org.jaalon.iacockpit.core.contract.Revision;
import org.jaalon.iacockpit.core.identity.Actor;
import org.jaalon.iacockpit.gateway.policy.Access;
import org.jaalon.iacockpit.gateway.policy.GatewayPolicy;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;

import java.util.UUID;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.*;

class GatewayPolicyTest {
    private final UUID id = UUID.randomUUID();

    @Test
    void aliasesResolveToTheSameItemWithoutConflatingKindsOrCollections() {
        Access project = new Access.Item(new ResourceId(Kind.PROJECT, id));
        Access action = new Access.Item(new ResourceId(Kind.ACTION, id));
        assertEquals(project, Access.item("project", id, "read").orElseThrow());
        assertEquals(project, Access.item("project-reference", id, "read").orElseThrow());
        assertEquals(action, Access.item("action", id, "read").orElseThrow());
        assertEquals(action, Access.item("project-action", id, "read").orElseThrow());
        assertEquals(action, Access.item("project-links", id, "link").orElseThrow());
        assertEquals(action, Access.item("project-links", id, "unlink").orElseThrow());
        assertNotEquals(action, project);
        assertNotEquals(action, Access.collection("project-actions", "read").orElseThrow());
        assertNotEquals(project, Access.collection("projects", "read").orElseThrow());
    }

    @Test
    void rejectsUnknownOrAmbiguousRequests() {
        assertTrue(Access.item("action", null, "read").isEmpty());
        assertTrue(Access.item("unknown", id, "read").isEmpty());
        assertTrue(Access.item("project-action", id, "update").isEmpty());
        assertTrue(Access.item("project-reference", id, "update").isEmpty());
        assertTrue(Access.item("project-links", id, "read").isEmpty());
        assertTrue(Access.item("action", id, "create").isEmpty());
        assertTrue(Access.collection("projects", "update").isEmpty());
        assertTrue(Access.collection("project-actions", "create").isEmpty());
        assertTrue(Access.collection(null, "read").isEmpty());
        assertTrue(Access.collection("actions", null).isEmpty());
        var actor = new Actor("local", "Local");
        var target = Access.item("project", id, "read").orElseThrow();
        assertFalse(GatewayPolicy.permits(null, actor.id(), target, "read"));
        assertFalse(GatewayPolicy.permits(actor, actor.id(), target, "link"));
        assertFalse(GatewayPolicy.permits(actor, actor.id(), target, null));
        assertFalse(GatewayPolicy.owns(actor, "another"));
    }

    static Stream<Arguments> revisionCases() {
        return Stream.of(
            Arguments.of(new Revision(Long.MAX_VALUE), true),
            Arguments.of(new Revision(0), false),
            Arguments.of(null, false));
    }

    @ParameterizedTest
    @MethodSource("revisionCases")
    void matchesOnlyTheCurrentRevision(Revision expected, boolean matches) {
        var current = new ProjectRef(id, new Revision(Long.MAX_VALUE));
        assertEquals(matches, GatewayPolicy.matches(expected, current.revision()));
    }

    @Test
    void validatesReferenceAndRevisionBounds() {
        assertThrows(IllegalArgumentException.class, () -> new Revision(-1));
        assertThrows(NullPointerException.class, () -> new ProjectRef(id, null));
        assertThrows(NullPointerException.class, () -> new ResourceId(null, id));
        assertThrows(NullPointerException.class, () -> new ResourceId(Kind.PROJECT, null));
    }
}
