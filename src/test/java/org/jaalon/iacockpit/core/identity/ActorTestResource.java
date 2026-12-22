package org.jaalon.iacockpit.core.identity;

import jakarta.inject.Inject;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;

@Path("/test/actor")
public class ActorTestResource {

    @Inject
    ActorProvider actorProvider;

    @GET
    @Produces(MediaType.APPLICATION_JSON)
    public Actor getActor() {
        return actorProvider.getCurrentActor();
    }
}
