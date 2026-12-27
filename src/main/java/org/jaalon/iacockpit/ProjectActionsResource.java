package org.jaalon.iacockpit;

import jakarta.inject.Inject;
import jakarta.ws.rs.DefaultValue;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.QueryParam;
import jakarta.ws.rs.core.MediaType;
import org.eclipse.microprofile.openapi.annotations.Operation;
import org.eclipse.microprofile.openapi.annotations.enums.SchemaType;
import org.eclipse.microprofile.openapi.annotations.media.Content;
import org.eclipse.microprofile.openapi.annotations.media.Schema;
import org.eclipse.microprofile.openapi.annotations.responses.APIResponse;
import org.eclipse.microprofile.openapi.annotations.tags.Tag;
import org.jaalon.iacockpit.action.ActionDTO;
import org.jaalon.iacockpit.action.ActionService;

import java.util.List;
import java.util.UUID;

@Path("/api/v1/projects")
@Produces(MediaType.APPLICATION_JSON)
@Tag(ref = "Project Resource")
public class ProjectActionsResource {

    @Inject
    ActionService actionService;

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
