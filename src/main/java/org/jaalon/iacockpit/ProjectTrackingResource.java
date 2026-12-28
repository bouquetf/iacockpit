package org.jaalon.iacockpit;

import jakarta.inject.Inject;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import org.eclipse.microprofile.openapi.annotations.Operation;
import org.eclipse.microprofile.openapi.annotations.media.Content;
import org.eclipse.microprofile.openapi.annotations.media.Schema;
import org.eclipse.microprofile.openapi.annotations.responses.APIResponse;
import org.eclipse.microprofile.openapi.annotations.tags.Tag;
import org.jaalon.iacockpit.project.ProjectService;

import java.util.UUID;

@Path("/api/v1/projects")
@Produces(MediaType.APPLICATION_JSON)
@Tag(ref = "Project Resource")
public class ProjectTrackingResource {
    @Inject
    ProjectService projects;

    @Inject
    TrackingReader tracking;

    @GET
    @Path("/{projectId}/tracking")
    @Operation(operationId = "apiV1ProjectsProjectIdTrackingGet")
    @APIResponse(responseCode = "200", description = "Project snapshot", content = @Content(
        mediaType = MediaType.APPLICATION_JSON, schema = @Schema(implementation = TrackingSnapshot.class)))
    @APIResponse(responseCode = "403", description = "Project read permission denied")
    @APIResponse(responseCode = "404", description = "Project or tracking unavailable")
    @APIResponse(responseCode = "503", description = "Tracking temporarily unavailable")
    public Response read(@PathParam("projectId") UUID id) {
        projects.getProject(id);
        return Response.ok(tracking.read(id)).header("Cache-Control", "no-store").build();
    }
}
