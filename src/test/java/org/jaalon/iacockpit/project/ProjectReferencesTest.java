package org.jaalon.iacockpit.project;

import jakarta.ws.rs.NotFoundException;
import org.jaalon.iacockpit.core.contract.ProjectRef;
import org.jaalon.iacockpit.core.contract.Revision;
import org.jaalon.iacockpit.core.identity.Actor;
import org.jaalon.iacockpit.gateway.SecurityGateway;
import org.junit.jupiter.api.Test;

import java.util.Optional;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.Mockito.*;

class ProjectReferencesTest {
    @Test
    void referenceRequiresCurrentOwnershipOnEveryLookup() {
        var service = new ProjectService();
        service.securityGateway = mock(SecurityGateway.class);
        service.projectRepository = mock(ProjectRepository.class);
        var owner = new Actor("owner", "Owner");
        var other = new Actor("other", "Other");
        var project = new Project(UUID.randomUUID(), "Empty", null, owner.id());
        project.revision = 8L;
        when(service.projectRepository.findByIdOptional(project.id)).thenReturn(Optional.of(project));
        when(service.securityGateway.item("project-reference", project.id, "read")).thenReturn(owner, other);
        doThrow(NotFoundException.class).when(service.securityGateway).requireOwner(other, owner.id());

        assertEquals(new ProjectRef(project.id, new Revision(8)), service.requireAccessible(project.id));
        verify(service.securityGateway).requireOwner(owner, owner.id());
        assertThrows(NotFoundException.class, () -> service.requireAccessible(project.id));
    }
}
