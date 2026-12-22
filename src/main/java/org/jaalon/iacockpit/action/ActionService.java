package org.jaalon.iacockpit.action;

import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import com.fasterxml.jackson.databind.node.ObjectNode;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.transaction.Transactional;
import jakarta.ws.rs.WebApplicationException;
import jakarta.ws.rs.core.Response;
import org.jaalon.iacockpit.audit.AuditService;
import org.jaalon.iacockpit.core.identity.ActorProvider;
import org.jaalon.iacockpit.gateway.SecurityGateway;
import org.jaalon.iacockpit.project.ProjectService;

import org.jaalon.iacockpit.core.idempotency.IdempotencyService;
import org.jaalon.iacockpit.core.idempotency.IdempotencyService.Command;
import org.jaalon.iacockpit.core.idempotency.IdempotentResult;
import jakarta.ws.rs.core.UriBuilder;
import java.net.URI;
import java.util.List;
import java.util.Objects;
import java.util.HashSet;
import java.util.UUID;

@ApplicationScoped
public class ActionService {

    @Inject
    ActionRepository actionRepository;

    @Inject
    ActionProjectLinkRepository actionProjectLinkRepository;

    @Inject
    ProjectService projectService;

    @Inject
    AuditService auditService;

    @Inject
    ActorProvider actorProvider;

    @Inject
    SecurityGateway securityGateway;

    @Inject
    IdempotencyService idempotencyService;

    public Action getAction(UUID id) {
        securityGateway.enforce("action", "read");
        Action action = actionRepository.findByIdOptional(id)
            .orElseThrow(() -> new WebApplicationException("Action not found", Response.Status.NOT_FOUND));

        var actor = actorProvider.getCurrentActor();
        if (!action.ownerId.equals(actor.id())) {
            throw new WebApplicationException("Action not found", Response.Status.NOT_FOUND);
        }

        return action;
    }

    private void checkProjects(Action action, UUID requestedProject) {
        var projects = new HashSet<UUID>();
        if (requestedProject != null) projects.add(requestedProject);
        if (action != null) {
            if (action.primaryProjectId != null) projects.add(action.primaryProjectId);
            actionProjectLinkRepository.findByActionId(action.id).forEach(link -> projects.add(link.id.projectId));
        }
        projects.forEach(projectService::getProject);
    }


    @Transactional
    public IdempotentResult createAction(ActionCreateRequest request, String idempotencyKey, String path, URI collection) {
        securityGateway.enforce("action", "create");
        checkProjects(null, request.primaryProjectId());
        var command = new Command(idempotencyKey, "POST", path, request);
        var replay = idempotencyService.replay(command, collection, body ->
            checkProjects(getAction(UUID.fromString(body.get("id").asText())), null));
        if (replay.isPresent()) return replay.get();

        var actor = actorProvider.getCurrentActor();
        UUID id = UUID.randomUUID();
        Action action = new Action(id, request.title(), request.description(), actor.id(), request.primaryProjectId());

        if (request.schedule() != null) {
            action.planning = new ActionPlanning(
                action,
                request.schedule().localDate(),
                request.schedule().timeZone(),
                request.schedule().precision(),
                request.schedule().state()
            );
        }

        actionRepository.persist(action);
        auditService.log("CREATE", "action/" + id, "Created action: " + request.title());

        actionRepository.flush();
        return idempotencyService.save(command, 201, ActionDTO.from(action), action.revision,
            UriBuilder.fromUri(collection).path(id.toString()).build());
    }

    @Transactional
    public IdempotentResult patchAction(UUID id, ActionPatchRequest request, Long ifMatch, String idempotencyKey, String path) {
        securityGateway.enforce("action", "update");
        Action action = getAction(id);
        checkProjects(action, request.primaryProjectId());
        var command = new Command(idempotencyKey, "PATCH", path, request);
        var replay = idempotencyService.replay(command, null, body -> {
            if (body.hasNonNull("primaryProjectId")) {
                checkProjects(null, UUID.fromString(body.get("primaryProjectId").asText()));
            }
        });
        if (replay.isPresent()) return replay.get();

        if (ifMatch != null && !ifMatch.equals(action.revision)) {
            throw new WebApplicationException("Revision mismatch", Response.Status.PRECONDITION_FAILED);
        }

        boolean changePrimary = request.primaryProjectId() != null && !request.primaryProjectId().equals(action.primaryProjectId);
        if (changePrimary) {
            rejectExistingLink(id, request.primaryProjectId(), ifMatch);
        }

        ObjectNode changes = JsonNodeFactory.instance.objectNode();

        if (request.title() != null && !request.title().equals(action.title)) {
            recordChange(changes, "title", action.title, request.title());
            action.title = request.title();
        }
        if (request.description() != null && !request.description().equals(action.description)) {
            changes.putObject("description").put("changed", true);
            action.description = request.description();
        }
        if (request.state() != null && request.state() != action.state) {
            if (!action.state.canTransitionTo(request.state())) {
                throw new WebApplicationException("Invalid state transition", Response.Status.BAD_REQUEST);
            }
            recordChange(changes, "state", action.state, request.state());
            action.state = request.state();
        }
        if (changePrimary) {
            recordChange(changes, "primaryProjectId", action.primaryProjectId, request.primaryProjectId());
            action.primaryProjectId = request.primaryProjectId();
        }

        var schedule = request.schedule();
        ActionPlanning firstPlanning = null;
        if (schedule != null && !schedule.equals(ActionPlanningDTO.from(action.planning))) {
            var planning = action.planning;
            if (planning == null) {
                planning = new ActionPlanning(action, null, null, null, null);
                firstPlanning = planning;
                recordChange(changes, "schedule.present", false, true);
            }
            action.updatedAt = java.time.OffsetDateTime.now();
            recordChange(changes, "schedule.localDate", planning.plannedDate, schedule.localDate());
            recordChange(changes, "schedule.timeZone", planning.timezone, schedule.timeZone());
            recordChange(changes, "schedule.precision", planning.precision, schedule.precision());
            recordChange(changes, "schedule.state", planning.status, schedule.state());
            planning.plannedDate = schedule.localDate();
            planning.timezone = schedule.timeZone();
            planning.precision = schedule.precision();
            planning.status = schedule.state();
        }

        if (!changes.isEmpty()) {
            actionRepository.persist(action);
            auditService.log("UPDATE", "action/" + id, changes.toString());
        }

        // Check the action version before cascading an insert with the same primary key.
        actionRepository.flush();
        if (firstPlanning != null) {
            action.planning = firstPlanning;
        }
        return idempotencyService.save(command, 200, ActionDTO.from(action), action.revision, null);
    }

    private static void recordChange(ObjectNode changes, String field, Object before, Object after) {
        if (!Objects.equals(before, after)) {
            changes.putObject(field)
                .put("before", Objects.toString(before, null))
                .put("after", Objects.toString(after, null));
        }
    }

    private void recheckLinkRevision(UUID actionId, Long ifMatch) {
        // The link query may see a later commit than the managed action. Read past the first-level cache.
        if (ifMatch != null && actionRepository.count("id = ?1 and revision = ?2", actionId, ifMatch) == 0) {
            throw new WebApplicationException("Revision mismatch", Response.Status.PRECONDITION_FAILED);
        }
    }

    private void rejectExistingLink(UUID actionId, UUID projectId, Long ifMatch) {
        if (actionProjectLinkRepository.findByIdOptional(new ActionProjectLink.Id(actionId, projectId)).isPresent()) {
            recheckLinkRevision(actionId, ifMatch);
            throw new WebApplicationException("Link already exists", Response.Status.CONFLICT);
        }
    }

    @Transactional
    public IdempotentResult addProjectLink(UUID actionId, UUID projectId, Long ifMatch, String idempotencyKey, String path) {
        securityGateway.enforce("action", "link");
        Action action = getAction(actionId);
        checkProjects(action, projectId);
        var command = new Command(idempotencyKey, "POST", path, projectId);
        var replay = idempotencyService.replay(command);
        if (replay.isPresent()) return replay.get();

        if (ifMatch != null && !ifMatch.equals(action.revision)) {
            throw new WebApplicationException("Revision mismatch", Response.Status.PRECONDITION_FAILED);
        }

        if (projectId.equals(action.primaryProjectId)) {
            throw new WebApplicationException("Project is already primary", Response.Status.CONFLICT);
        }

        rejectExistingLink(actionId, projectId, ifMatch);

        auditService.log("LINK_ADDED", "action/" + actionId, "Added link to project " + projectId);
        advanceLinkRevision(action);
        actionProjectLinkRepository.persist(new ActionProjectLink(actionId, projectId));
        return idempotencyService.save(command, 204, null, action.revision,
            null);
    }

    @Transactional
    public IdempotentResult removeProjectLink(UUID actionId, UUID projectId, Long ifMatch, String idempotencyKey, String path) {
        securityGateway.enforce("action", "unlink");
        Action action = getAction(actionId);
        checkProjects(action, projectId);
        var command = new Command(idempotencyKey, "DELETE", path, null);
        var replay = idempotencyService.replay(command);
        if (replay.isPresent()) return replay.get();

        if (ifMatch != null && !ifMatch.equals(action.revision)) {
            throw new WebApplicationException("Revision mismatch", Response.Status.PRECONDITION_FAILED);
        }

        var existingLink = actionProjectLinkRepository.findByIdOptional(new ActionProjectLink.Id(actionId, projectId));
        if (existingLink.isEmpty()) {
            recheckLinkRevision(actionId, ifMatch);
            throw new WebApplicationException("Link not found", Response.Status.NOT_FOUND);
        }

        auditService.log("LINK_REMOVED", "action/" + actionId, "Removed link to project " + projectId);
        advanceLinkRevision(action);
        actionProjectLinkRepository.deleteByActionIdAndProjectId(actionId, projectId);
        return idempotencyService.save(command, 204, null, action.revision,
            null);
    }

    private void advanceLinkRevision(Action action) {
        // Check the managed parent's version before Hibernate can insert or delete the same link.
        action.updatedAt = java.time.OffsetDateTime.now();
        actionRepository.flush();
    }

    public List<Action> listActionsForProject(UUID projectId, boolean includeLinked) {
        securityGateway.enforce("action", "read");
        projectService.getProject(projectId);

        return actionRepository.findForProject(projectId, actorProvider.getCurrentActor().id(), includeLinked);
    }

}
