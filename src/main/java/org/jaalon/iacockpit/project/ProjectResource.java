package org.jaalon.iacockpit.project;

import org.jaalon.iacockpit.core.exception.InputProblem;
import org.jaalon.iacockpit.core.exception.ReportInputProblems;
import org.eclipse.microprofile.openapi.annotations.headers.Header;
import jakarta.inject.Inject;
import org.jaalon.iacockpit.gateway.SecurityGateway;
import jakarta.persistence.OptimisticLockException;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;
import org.eclipse.microprofile.openapi.annotations.Operation;
import org.eclipse.microprofile.openapi.annotations.parameters.Parameter;
import org.jaalon.iacockpit.core.idempotency.IdempotencyKeys;
import jakarta.ws.rs.*;
import jakarta.ws.rs.core.*;
import org.jaalon.iacockpit.action.ActionDTO;
import org.jaalon.iacockpit.action.ActionService;
import org.eclipse.microprofile.openapi.annotations.responses.APIResponse;
import org.eclipse.microprofile.openapi.annotations.media.Content;
import org.eclipse.microprofile.openapi.annotations.media.Schema;
import org.eclipse.microprofile.openapi.annotations.enums.SchemaType;

import java.util.List;
import java.util.UUID;
import static org.jaalon.iacockpit.core.IfMatch.parseRevision;

@Path("/api/v1/projects")
@Produces(MediaType.APPLICATION_JSON)
public class ProjectResource {

    @Inject
    ProjectService projectService;

    @Inject
    ActionService actionService;

    @GET
    @Operation(operationId = "apiV1ProjectsGet")
    @APIResponse(responseCode = "200", description = "OK", content = @Content(
        mediaType = MediaType.APPLICATION_JSON, schema = @Schema(type = SchemaType.ARRAY, implementation = ProjectDTO.class)))
    @APIResponse(responseCode = "403", description = "Project read permission denied")
    @Produces(MediaType.APPLICATION_JSON)
    public List<ProjectDTO> list() {
        return projectService.listProjects().stream()
            .map(ProjectDTO::from)
            .toList();
    }

    @GET
    @Operation(operationId = "apiV1ProjectsIdGet")
    @Path("/{id}")
    @APIResponse(responseCode = "200", description = "OK", content = @Content(
        mediaType = MediaType.APPLICATION_JSON, schema = @Schema(implementation = ProjectDTO.class)),
        headers = @Header(name = "ETag", schema = @Schema(type = SchemaType.STRING)))
    @APIResponse(responseCode = "403", description = "Project read permission denied")
    @APIResponse(responseCode = "404", description = "Project not found or owned by another actor")
    @Produces(MediaType.APPLICATION_JSON)
    public Response get(@PathParam("id") UUID id) {
        Project project = projectService.getProject(id);
        return Response.ok(ProjectDTO.from(project))
            .tag(String.valueOf(project.revision))
            .build();
    }

    @POST
    @Operation(operationId = "apiV1ProjectsPost")
    @Consumes(MediaType.APPLICATION_JSON)
    @Produces(MediaType.APPLICATION_JSON)
    @APIResponse(responseCode = "201", description = "Project created",
        content = @Content(mediaType = MediaType.APPLICATION_JSON, schema = @Schema(implementation = ProjectDTO.class)),
        headers = {@Header(name = "ETag", schema = @Schema(type = SchemaType.STRING)),
            @Header(name = "Location", schema = @Schema(type = SchemaType.STRING))})
    @ReportInputProblems
    @APIResponse(responseCode = "400", description = "Invalid input or state transition",
        content = @Content(mediaType = "application/problem+json", schema = @Schema(implementation = InputProblem.class)))
    @APIResponse(responseCode = "403", description = "Permission denied")
    @APIResponse(responseCode = "409", description = "Idempotency key conflict")
    @APIResponse(responseCode = "404", description = "Replay outside the current actor's scope")
    public Response create(@Parameter(required = true, schema = @Schema(maxLength = 255))
                           @HeaderParam("Idempotency-Key") String idempotencyKey,
                           @NotNull @Valid ProjectCreateRequest request,
                           @Context UriInfo uriInfo) {
        IdempotencyKeys.validate(idempotencyKey);

        return projectService.createProject(request, idempotencyKey, uriInfo.getPath(), uriInfo.getAbsolutePath()).toResponse();
    }

    @PATCH
    @Operation(operationId = "apiV1ProjectsIdPatch")
    @APIResponse(responseCode = "200", description = "Project updated", content = @Content(
        mediaType = MediaType.APPLICATION_JSON, schema = @Schema(implementation = ProjectDTO.class)),
        headers = @Header(name = "ETag", schema = @Schema(type = SchemaType.STRING)))
    @Path("/{id}")
    @Consumes(MediaType.APPLICATION_JSON)
    @Produces(MediaType.APPLICATION_JSON)
    @ReportInputProblems
    @APIResponse(responseCode = "400", description = "Invalid input or state transition",
        content = @Content(mediaType = "application/problem+json", schema = @Schema(implementation = InputProblem.class)))
    @APIResponse(responseCode = "403", description = "Permission denied")
    @APIResponse(responseCode = "404", description = "Resource not found or owned by another actor")
    @APIResponse(responseCode = "409", description = "Idempotency key conflict")
    @APIResponse(responseCode = "412", description = "Revision mismatch")
    @APIResponse(responseCode = "428", description = "If-Match required")
    public Response patch(@PathParam("id") UUID id,
                          @Parameter(required = true, schema = @Schema(maxLength = 255))
                          @HeaderParam("Idempotency-Key") String idempotencyKey,
                          @Parameter(required = true) @HeaderParam("If-Match") String ifMatch,
                          @NotNull @Valid ProjectPatchRequest request,
                          @Context UriInfo uriInfo) {
        IdempotencyKeys.validate(idempotencyKey);
        long revision = parseRevision(ifMatch);

        try {
            return projectService.patchProject(id, request, revision, idempotencyKey, uriInfo.getPath()).toResponse();
        } catch (OptimisticLockException conflict) {
            return SecurityGateway.conflict(projectService.getProject(id).revision);
        }
    }

    @GET
    @Operation(operationId = "apiV1ProjectsProjectIdActionsGet")
    @Path("/{projectId}/actions")
    @APIResponse(responseCode = "200", description = "OK", content = @Content(
        mediaType = MediaType.APPLICATION_JSON, schema = @Schema(type = SchemaType.ARRAY, implementation = ActionDTO.class)))
    @APIResponse(responseCode = "403", description = "Project or action read permission denied")
    @APIResponse(responseCode = "404", description = "Project not found or owned by another actor")
    public List<ActionDTO> listActions(@PathParam("projectId") UUID projectId,
                                       @QueryParam("includeLinked") @DefaultValue("false") boolean includeLinked) {
        return actionService.listActionsForProject(projectId, includeLinked).stream()
            .map(ActionDTO::from)
            .toList();
    }
}
