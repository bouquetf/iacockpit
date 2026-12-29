package org.jaalon.iacockpit.modeling;

import com.fasterxml.jackson.databind.JsonNode;
import jakarta.inject.Inject;
import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.HeaderParam;
import jakarta.ws.rs.POST;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.Context;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import jakarta.ws.rs.core.UriInfo;
import org.eclipse.microprofile.openapi.annotations.Operation;
import org.eclipse.microprofile.openapi.annotations.enums.SchemaType;
import org.eclipse.microprofile.openapi.annotations.headers.Header;
import org.eclipse.microprofile.openapi.annotations.media.Content;
import org.eclipse.microprofile.openapi.annotations.media.Schema;
import org.eclipse.microprofile.openapi.annotations.parameters.Parameter;
import org.eclipse.microprofile.openapi.annotations.parameters.RequestBody;
import org.eclipse.microprofile.openapi.annotations.responses.APIResponse;
import org.jaalon.iacockpit.core.exception.InputProblem;
import org.jaalon.iacockpit.core.exception.ReportInputProblems;

import java.util.UUID;

@Path("/api/v1/projects/{projectId}/model-drafts")
@Produces(MediaType.APPLICATION_JSON)
@APIResponse(responseCode = "403", description = "Permission denied")
@APIResponse(responseCode = "404", description = "Project or draft not found in the current scope")
@APIResponse(responseCode = "503", description = "Authorization unavailable")
public class ModelDraftResource {
    @Inject
    ModelDraftService service;

    @POST
    @Consumes(MediaType.APPLICATION_JSON)
    @ReportInputProblems
    @Operation(operationId = "createModelDraft")
    @APIResponse(responseCode = "201", description = "Draft created",
        content = @Content(schema = @Schema(implementation = ModelDraft.class)),
        headers = {@Header(name = "ETag", schema = @Schema(type = SchemaType.STRING)),
            @Header(name = "Location", schema = @Schema(type = SchemaType.STRING))})
    @APIResponse(responseCode = "400", description = "Invalid draft or idempotency key",
        content = @Content(mediaType = "application/problem+json", schema = @Schema(implementation = InputProblem.class)))
    @APIResponse(responseCode = "409", description = "Idempotency key conflict")
    public Response create(@PathParam("projectId") UUID projectId,
                           @Parameter(required = true, schema = @Schema(maxLength = 255))
                           @HeaderParam("Idempotency-Key") String key,
                           @RequestBody(required = true, content = @Content(
                               schema = @Schema(implementation = ModelDraftRequest.class))) JsonNode body,
                           @Context UriInfo uri) {
        return service.create(projectId, body, key, uri.getPath(), uri.getAbsolutePath()).toResponse();
    }

    @GET
    @Path("/{draftId}")
    @Operation(operationId = "getModelDraft")
    @APIResponse(responseCode = "200", description = "Draft",
        content = @Content(schema = @Schema(implementation = ModelDraft.class)),
        headers = @Header(name = "ETag", schema = @Schema(type = SchemaType.STRING)))
    public Response get(@PathParam("projectId") UUID projectId, @PathParam("draftId") UUID draftId) {
        var draft = service.get(projectId, draftId);
        return Response.ok(draft).tag(Long.toString(draft.revision())).build();
    }
}
