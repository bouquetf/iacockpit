package org.jaalon.iacockpit.gateway;

import jakarta.inject.Inject;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;

@Path("/test/gateway")
public class GatewayTestResource {

    @Inject
    SecurityGateway gateway;

    @GET
    public String test() {
        gateway.enforce("test-resource", "read");
        return "ok";
    }
}
