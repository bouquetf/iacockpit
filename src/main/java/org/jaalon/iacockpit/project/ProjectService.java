package org.jaalon.iacockpit.project;

import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.transaction.Transactional;
import jakarta.ws.rs.WebApplicationException;
import jakarta.ws.rs.core.Response;
import org.jaalon.iacockpit.audit.AuditService;
import org.jaalon.iacockpit.core.identity.ActorProvider;
import org.jaalon.iacockpit.gateway.SecurityGateway;

import org.jaalon.iacockpit.core.idempotency.IdempotencyService;
import org.jaalon.iacockpit.core.idempotency.IdempotencyService.Command;
import org.jaalon.iacockpit.core.idempotency.IdempotentResult;
import jakarta.ws.rs.core.UriBuilder;
import java.net.URI;
import java.util.List;
import java.util.UUID;

@ApplicationScoped
public class ProjectService {

    @Inject
    ProjectRepository projectRepository;

    @Inject
    AuditService auditService;

    @Inject
    ActorProvider actorProvider;

    @Inject
    SecurityGateway securityGateway;

    @Inject
    IdempotencyService idempotencyService;

    public List<Project> listProjects() {
        securityGateway.enforce("project", "read");
        var actor = actorProvider.getCurrentActor();
        // UC-06: Visibility filter
        return projectRepository.findByOwnerId(actor.id());
    }

    public Project getProject(UUID id) {
        securityGateway.enforce("project", "read");
        Project project = projectRepository.findByIdOptional(id)
            .orElseThrow(() -> new WebApplicationException("Project not found", Response.Status.NOT_FOUND));

        var actor = actorProvider.getCurrentActor();
        if (!project.ownerId.equals(actor.id())) {
            // Do not disclose project existence/content
            throw new WebApplicationException("Project not found", Response.Status.NOT_FOUND);
        }

        return project;
    }

    @Transactional
    public IdempotentResult createProject(ProjectCreateRequest request, String idempotencyKey, String path, URI collection) {
        securityGateway.enforce("project", "create");
        var command = new Command(idempotencyKey, "POST", path, request);
        var replay = idempotencyService.replay(command, collection, body ->
            getProject(UUID.fromString(body.get("id").asText())));
        if (replay.isPresent()) return replay.get();

        var actor = actorProvider.getCurrentActor();
        UUID id = UUID.randomUUID();
        Project project = new Project(id, request.name(), request.description(), actor.id());

        projectRepository.persist(project);

        auditService.log("CREATE", "project/" + id, "Created project: " + request.name());

        projectRepository.flush();
        return idempotencyService.save(command, 201, ProjectDTO.from(project), project.revision,
            UriBuilder.fromUri(collection).path(id.toString()).build());
    }


    @Transactional
    public IdempotentResult patchProject(UUID id, ProjectPatchRequest request, Long ifMatch, String idempotencyKey, String path) {
        securityGateway.enforce("project", "update");
        Project project = getProject(id);
        var command = new Command(idempotencyKey, "PATCH", path, request);
        var replay = idempotencyService.replay(command);
        if (replay.isPresent()) return replay.get();

        if (ifMatch != null && !ifMatch.equals(project.revision)) {
            throw new WebApplicationException("Revision mismatch", Response.Status.PRECONDITION_FAILED);
        }

        StringBuilder auditDetails = new StringBuilder("Updated project " + id + ":");
        boolean changed = false;

        if (request.name() != null && !request.name().equals(project.name)) {
            auditDetails.append(" name: ").append(project.name).append(" -> ").append(request.name());
            project.name = request.name();
            changed = true;
        }

        if (request.description() != null && !request.description().equals(project.description)) {
            auditDetails.append(" description updated");
            project.description = request.description();
            changed = true;
        }

        if (request.status() != null && request.status() != project.status) {
            if (!project.status.canTransitionTo(request.status())) {
                throw new WebApplicationException("Invalid status transition from " + project.status + " to " + request.status(), Response.Status.BAD_REQUEST);
            }
            auditDetails.append(" status: ").append(project.status).append(" -> ").append(request.status());
            project.status = request.status();
            changed = true;
        }

        if (changed) {
            projectRepository.persist(project);
            auditService.log("UPDATE", "project/" + id, auditDetails.toString());
        }

        projectRepository.flush();
        return idempotencyService.save(command, 200, ProjectDTO.from(project), project.revision,
            null);
    }
}
