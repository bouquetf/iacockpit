package org.jaalon.iacockpit.chat;

import jakarta.inject.Inject;
import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.POST;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import org.eclipse.microprofile.openapi.annotations.Operation;
import org.eclipse.microprofile.openapi.annotations.media.Content;
import org.eclipse.microprofile.openapi.annotations.media.Schema;
import org.eclipse.microprofile.openapi.annotations.responses.APIResponse;
import org.jaalon.iacockpit.core.exception.UnauthorizedException;
import org.jaalon.iacockpit.gateway.SecurityGateway;
import org.jboss.logging.Logger;

import java.util.concurrent.TimeUnit;

@Path("/api/v1/local-chat")
public class LocalChatResource {
    private static final Logger LOG = Logger.getLogger(LocalChatResource.class);

    public record LocalChatRequest(@Schema(required = true, minLength = 1, maxLength = 4096) String message) {}

    @Inject
    SecurityGateway gateway;

    @Inject
    ModelRunner runner;

    @POST
    @Consumes(MediaType.APPLICATION_JSON)
    @Produces(MediaType.APPLICATION_JSON)
    @Operation(operationId = "sendLocalChat")
    @APIResponse(responseCode = "200", description = "Local model reply",
        content = @Content(schema = @Schema(implementation = LocalChatReply.class)))
    @APIResponse(responseCode = "400", description = "Expected a nonblank message of at most 4096 characters")
    @APIResponse(responseCode = "403", description = "Local chat permission denied")
    @APIResponse(responseCode = "503", description = "Local chat disabled, unavailable or timed out")
    public Response send(LocalChatRequest request) {
        long start = System.nanoTime();
        int status = 503;
        try {
            gateway.requireLocalChat();
            if (request == null || request.message() == null || request.message().isBlank()
                    || request.message().length() > 4096) {
                status = 400;
                return Response.status(status).build();
            }
            var reply = runner.ask(request.message());
            if (reply == null) return Response.status(status).build();
            status = 200;
            return Response.ok(reply).header("Cache-Control", "no-store").build();
        } catch (UnauthorizedException denied) {
            status = 403;
            return Response.status(status).build();
        } finally {
            LOG.infof("local-chat status=%d elapsedMs=%d", status, TimeUnit.NANOSECONDS.toMillis(System.nanoTime() - start));
        }
    }
}
