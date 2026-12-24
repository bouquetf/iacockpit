package org.jaalon.iacockpit.action;

import org.jaalon.iacockpit.core.exception.InputProblem;
import org.jaalon.iacockpit.core.exception.ReportInputProblems;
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
import java.util.UUID;
import static org.jaalon.iacockpit.core.IfMatch.parseRevision;
import org.eclipse.microprofile.openapi.annotations.enums.SchemaType;
import org.eclipse.microprofile.openapi.annotations.headers.Header;
import org.eclipse.microprofile.openapi.annotations.media.Content;
import org.eclipse.microprofile.openapi.annotations.media.Schema;
import org.eclipse.microprofile.openapi.annotations.responses.APIResponse;

@Path("/api/v1/actions")
@Produces(MediaType.APPLICATION_JSON)
public class ActionResource {

    @Inject
    ActionService actionService;

    @GET
    @Operation(operationId = "apiV1ActionsIdGet")
    @APIResponse(responseCode = "403", description = "Action read permission denied")
    @APIResponse(responseCode = "404", description = "Action not found or owned by another actor")
    @Path("/{id}")
    @APIResponse(responseCode = "200", description = "Current action",
        content = @Content(mediaType = MediaType.APPLICATION_JSON, schema = @Schema(implementation = ActionDTO.class)),
        headers = @Header(name = "ETag", schema = @Schema(type = SchemaType.STRING)))
    public Response get(@PathParam("id") UUID id) {
        Action action = actionService.getAction(id);
        return Response.ok(ActionDTO.from(action))
            .tag(String.valueOf(action.revision))
            .build();
    }

    @POST
    @Operation(operationId = "apiV1ActionsPost")
    @Consumes(MediaType.APPLICATION_JSON)
    @APIResponse(responseCode = "201", description = "Action created",
        content = @Content(mediaType = MediaType.APPLICATION_JSON, schema = @Schema(implementation = ActionDTO.class)),
        headers = {@Header(name = "ETag", schema = @Schema(type = SchemaType.STRING)),
            @Header(name = "Location", schema = @Schema(type = SchemaType.STRING))})
    @ReportInputProblems
    @APIResponse(responseCode = "400", description = "Invalid input or state transition",
        content = @Content(mediaType = "application/problem+json", schema = @Schema(implementation = InputProblem.class)))
    @APIResponse(responseCode = "403", description = "Permission denied")
    @APIResponse(responseCode = "404", description = "Resource not found or owned by another actor")
    @APIResponse(responseCode = "409", description = "Idempotency key conflict")
    public Response create(@Parameter(required = true, schema = @Schema(maxLength = 255))
                           @HeaderParam("Idempotency-Key") String idempotencyKey,
                           @NotNull @Valid ActionCreateRequest request,
                           @Context UriInfo uriInfo) {
        IdempotencyKeys.validate(idempotencyKey);

        return actionService.createAction(request, idempotencyKey, uriInfo.getPath(), uriInfo.getAbsolutePath()).toResponse();
    }

    @PATCH
    @Operation(operationId = "apiV1ActionsIdPatch")
    @APIResponse(responseCode = "409", description = "Project already linked or idempotency key conflict")
    @APIResponse(responseCode = "412", description = "Revision mismatch")
    @Path("/{id}")
    @Consumes(MediaType.APPLICATION_JSON)
    @APIResponse(responseCode = "200", description = "Action updated",
        content = @Content(mediaType = MediaType.APPLICATION_JSON, schema = @Schema(implementation = ActionDTO.class)),
        headers = @Header(name = "ETag", schema = @Schema(type = SchemaType.STRING)))
    @ReportInputProblems
    @APIResponse(responseCode = "400", description = "Invalid input or state transition",
        content = @Content(mediaType = "application/problem+json", schema = @Schema(implementation = InputProblem.class)))
    @APIResponse(responseCode = "403", description = "Permission denied")
    @APIResponse(responseCode = "404", description = "Resource not found or owned by another actor")
    @APIResponse(responseCode = "428", description = "If-Match required")
    public Response patch(@PathParam("id") UUID id,
                          @Parameter(required = true, schema = @Schema(maxLength = 255))
                          @HeaderParam("Idempotency-Key") String idempotencyKey,
                          @Parameter(required = true) @HeaderParam("If-Match") String ifMatch,
                          @NotNull @Valid ActionPatchRequest request,
                          @Context UriInfo uriInfo) {
        IdempotencyKeys.validate(idempotencyKey);
        Long revision = parseRevision(ifMatch);

        try {
            return actionService.patchAction(id, request, revision, idempotencyKey, uriInfo.getPath()).toResponse();
        } catch (OptimisticLockException conflict) {
            return SecurityGateway.conflict(actionService.getAction(id).revision);
        }
    }

    @POST
    @Operation(operationId = "apiV1ActionsIdProjectLinksPost")
    @Path("/{id}/project-links")
    @APIResponse(responseCode = "409", description = "Project already primary or linked, or idempotency key conflict")
    @APIResponse(responseCode = "412", description = "Revision mismatch")
    @Consumes(MediaType.APPLICATION_JSON)
    @APIResponse(responseCode = "204", description = "Project link added",
        headers = @Header(name = "ETag", schema = @Schema(type = SchemaType.STRING)))
    @ReportInputProblems
    @APIResponse(responseCode = "400", description = "Invalid input or state transition",
        content = @Content(mediaType = "application/problem+json", schema = @Schema(implementation = InputProblem.class)))
    @APIResponse(responseCode = "403", description = "Permission denied")
    @APIResponse(responseCode = "404", description = "Resource not found or owned by another actor")
    @APIResponse(responseCode = "428", description = "If-Match required")
    public Response addLink(@PathParam("id") UUID id,
                            @Parameter(required = true, schema = @Schema(maxLength = 255))
                            @HeaderParam("Idempotency-Key") String idempotencyKey,
                            @Parameter(required = true) @HeaderParam("If-Match") String ifMatch,
                            @NotNull @Valid ActionProjectLinkRequest request,
                            @Context UriInfo uriInfo) {
        IdempotencyKeys.validate(idempotencyKey);
        Long revision = parseRevision(ifMatch);

        try {
            return actionService.addProjectLink(id, request.projectId(), revision, idempotencyKey, uriInfo.getPath()).toResponse();
        } catch (OptimisticLockException conflict) {
            return linkConflict(id, revision, conflict);
        }
    }

    @DELETE
    @Operation(operationId = "apiV1ActionsIdProjectLinksProjectIdDelete")
    @APIResponse(responseCode = "412", description = "Revision mismatch")
    @Path("/{id}/project-links/{projectId}")
    @APIResponse(responseCode = "204", description = "Project link removed",
        headers = @Header(name = "ETag", schema = @Schema(type = SchemaType.STRING)))
    @ReportInputProblems
    @APIResponse(responseCode = "400", description = "Invalid input or state transition",
        content = @Content(mediaType = "application/problem+json", schema = @Schema(implementation = InputProblem.class)))
    @APIResponse(responseCode = "403", description = "Permission denied")
    @APIResponse(responseCode = "404", description = "Resource not found or owned by another actor")
    @APIResponse(responseCode = "409", description = "Idempotency key conflict")
    @APIResponse(responseCode = "428", description = "If-Match required")
    public Response removeLink(@PathParam("id") UUID id,
                               @PathParam("projectId") UUID projectId,
                               @Parameter(required = true, schema = @Schema(maxLength = 255))
                               @HeaderParam("Idempotency-Key") String idempotencyKey,
                               @Parameter(required = true) @HeaderParam("If-Match") String ifMatch,
                               @Context UriInfo uriInfo) {
        IdempotencyKeys.validate(idempotencyKey);
        Long revision = parseRevision(ifMatch);

        try {
            return actionService.removeProjectLink(id, projectId, revision, idempotencyKey, uriInfo.getPath()).toResponse();
        } catch (OptimisticLockException conflict) {
            return linkConflict(id, revision, conflict);
        }
    }

    private Response linkConflict(UUID id, Long revision, OptimisticLockException conflict) {
        // The transactional service has rolled back, so this read sees the committed version.
        long current = actionService.getAction(id).revision;
        if (revision == current) throw conflict;
        return SecurityGateway.conflict(current);
    }

}
