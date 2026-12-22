package org.jaalon.iacockpit.action;

import jakarta.ws.rs.WebApplicationException;
import org.jaalon.iacockpit.audit.AuditService;
import org.jaalon.iacockpit.core.idempotency.IdempotencyService;
import org.jaalon.iacockpit.core.identity.Actor;
import org.jaalon.iacockpit.core.identity.ActorProvider;
import org.jaalon.iacockpit.gateway.SecurityGateway;
import org.jaalon.iacockpit.project.ProjectService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;

import java.time.LocalDate;
import java.util.Optional;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.Mockito.*;

class ActionServiceTest {
    private final UUID primary = UUID.randomUUID();
    private final Action action = new Action(UUID.randomUUID(), "Review", null, "owner", primary);
    private final String path = "/api/v1/actions/" + action.id;
    private final ActionService service = new ActionService();

    @BeforeEach
    void setUp() {
        action.revision = 7L;
        service.actionRepository = mock(ActionRepository.class);
        service.actionProjectLinkRepository = mock(ActionProjectLinkRepository.class);
        service.projectService = mock(ProjectService.class);
        service.auditService = mock(AuditService.class);
        service.actorProvider = mock(ActorProvider.class);
        service.securityGateway = mock(SecurityGateway.class);
        service.idempotencyService = mock(IdempotencyService.class);
        when(service.actorProvider.getCurrentActor()).thenReturn(new Actor(action.ownerId, "Owner"));
        when(service.actionRepository.findByIdOptional(action.id)).thenReturn(Optional.of(action));
    }

    @Test
    void linksTheOriginalActionToASecondaryProject() {
        var secondary = UUID.randomUUID();
        var expected = new ActionProjectLink.Id(action.id, secondary);
        service.addProjectLink(action.id, secondary, 7L, "link", path + "/project-links");

        var link = ArgumentCaptor.forClass(ActionProjectLink.class);
        verify(service.actionProjectLinkRepository).persist(link.capture());
        assertEquals(expected, link.getValue().id);
        assertEquals(primary, action.primaryProjectId);
        verify(service.auditService).log(eq("LINK_ADDED"), eq("action/" + expected.actionId), contains(secondary.toString()));
    }

    @Test
    void rejectsThePrimaryProjectWithoutChangingTheActionOrLinks() {
        var before = ActionDTO.from(action);
        var error = assertThrows(WebApplicationException.class,
            () -> service.addProjectLink(action.id, primary, 7L, "link", path + "/project-links"));

        assertEquals(409, error.getResponse().getStatus());
        assertEquals(before, ActionDTO.from(action));
        verify(service.actionRepository).findByIdOptional(action.id);
        verify(service.actionProjectLinkRepository).findByActionId(action.id);
        verifyNoMoreInteractions(service.actionRepository, service.actionProjectLinkRepository);
        verifyNoInteractions(service.auditService);
        verify(service.idempotencyService, never()).save(any(), anyInt(), any(), any(), any());
    }

    @Test
    void updatesScheduleAndActionStateIndependently() {
        action.state = ActionState.IN_PROGRESS;
        action.planning = new ActionPlanning(action, LocalDate.of(2026, 12, 20), "UTC", "DAY", "OPEN");
        var moved = new ActionPlanningDTO(LocalDate.of(2026, 12, 22), "Europe/Paris", "DAY", "OPEN");
        var reschedule = new ActionPatchRequest(null, null, null, null, moved);
        service.patchAction(action.id, reschedule, action.revision, "move", path);
        assertEquals(ActionState.IN_PROGRESS, action.state);
        assertEquals(moved, ActionPlanningDTO.from(action.planning));

        var complete = new ActionPatchRequest(null, null, ActionState.COMPLETED, null, null);
        service.patchAction(action.id, complete, action.revision, "complete", path);
        assertEquals(ActionState.COMPLETED, action.state);
        assertEquals(moved, ActionPlanningDTO.from(action.planning));
    }
}
