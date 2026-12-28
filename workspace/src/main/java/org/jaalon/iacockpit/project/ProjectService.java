package org.jaalon.iacockpit.project;

import org.jaalon.iacockpit.core.contract.ResourceId;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.transaction.Transactional;
import jakarta.ws.rs.WebApplicationException;
import jakarta.ws.rs.core.Response;
import org.jaalon.iacockpit.audit.AuditService;
import org.jaalon.iacockpit.core.contract.ProjectReferences;
import org.jaalon.iacockpit.core.contract.ProjectRef;
import org.jaalon.iacockpit.core.contract.Revision;
import org.jaalon.iacockpit.gateway.SecurityGateway;

import org.jaalon.iacockpit.core.idempotency.IdempotencyService;
import org.jaalon.iacockpit.core.idempotency.IdempotencyService.Command;
import org.jaalon.iacockpit.core.idempotency.IdempotentResult;
import jakarta.ws.rs.core.UriBuilder;
import java.net.URI;
import java.util.List;
import java.util.UUID;

@ApplicationScoped
public class ProjectService implements ProjectReferences {

    @Inject
    ProjectRepository projectRepository;

    @Inject
    AuditService auditService;

    @Inject
    SecurityGateway securityGateway;

    @Inject
    IdempotencyService idempotencyService;

    @Inject
    ProfileCatalog catalog;

    public ProfileCatalog.Result profiles(UUID projectId) {
        securityGateway.collection("projects", "read");
        if (projectId != null) getProject(projectId);
        return catalog.list(projectId);
    }

    public List<Project> listProjects() {
        var actor = securityGateway.collection("projects", "read");
        var projects = projectRepository.findByOwnerId(actor.id());
        projects.forEach(project -> securityGateway.requireOwner(
            securityGateway.item("project", project.id, "read"), project.ownerId));
        return projects;
    }

    public Project getProject(UUID id) {
        return visibleProject("project", id);
    }

    @Override
    public ProjectRef requireAccessible(UUID id) {
        var project = visibleProject("project-reference", id);
        return new ProjectRef(project.id, new Revision(project.revision));
    }

    private Project visibleProject(String alias, UUID id) {
        var actor = securityGateway.item(alias, id, "read");
        Project project = projectRepository.findByIdOptional(id)
            .orElseThrow(() -> new WebApplicationException("Project not found", Response.Status.NOT_FOUND));
        securityGateway.requireOwner(actor, project.ownerId);
        return project;
    }

    @Transactional
    public IdempotentResult createProject(ProjectCreateRequest request, String idempotencyKey, String path, URI collection) {
        var actor = securityGateway.collection("projects", "create");
        var command = new Command(idempotencyKey, "POST", path, request);
        var replay = idempotencyService.replay(command, collection, body ->
            getProject(UUID.fromString(body.get("id").asText())));
        if (replay.isPresent()) return replay.get();

        UUID id = UUID.randomUUID();
        Project project = new Project(id, request.name(), request.description(), actor.id());
        if (request.profileRevision() != null) {
            project.profile = catalog.require(request.profileRevision(), null);
        }

        projectRepository.persist(project);

        auditService.log("CREATE", "project/" + id, "Created project"
            + (project.profile == null ? "" : " with profile " + project.profile.revision()));

        projectRepository.flush();
        auditService.recordEvent(new ResourceId(ResourceId.Kind.PROJECT, id), project.revision, "CREATE");
        return idempotencyService.save(command, 201, ProjectDTO.from(project), project.revision,
            UriBuilder.fromUri(collection).path(id.toString()).build());
    }


    @Transactional
    public IdempotentResult patchProject(UUID id, ProjectPatchRequest request, Long ifMatch, String idempotencyKey, String path) {
        securityGateway.item("project", id, "update");
        Project project = getProject(id);
        var command = new Command(idempotencyKey, "PATCH", path, request);
        var replay = idempotencyService.replay(command);
        if (replay.isPresent()) return replay.get();

        securityGateway.requireCurrent(ifMatch, project.revision);

        StringBuilder auditDetails = new StringBuilder("Updated project " + id + ":");
        boolean changed = false;

        if (request.profileRevision() != null
                && (project.profile == null || !request.profileRevision().equals(project.profile.revision()))) {
            project.profile = catalog.require(request.profileRevision(), id);
            auditDetails.append(" profile updated to ").append(project.profile.revision());
            changed = true;
        }

        if (request.name() != null && !request.name().equals(project.name)) {
            auditDetails.append(" name updated");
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
        if (changed) {
            auditService.recordEvent(new ResourceId(ResourceId.Kind.PROJECT, id), project.revision, "UPDATE");
        }
        return idempotencyService.save(command, 200, ProjectDTO.from(project), project.revision,
            null);
    }
}
