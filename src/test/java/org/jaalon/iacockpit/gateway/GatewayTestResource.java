package org.jaalon.iacockpit.gateway;

import jakarta.inject.Inject;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;

@Path("/test/gateway")
public class GatewayTestResource {

    @Inject
    SecurityGateway gateway;

    @GET
    public Response test() {
        gateway.collection("projects", "read");
        return Response.ok("ok", MediaType.TEXT_PLAIN).build();
    }
}
