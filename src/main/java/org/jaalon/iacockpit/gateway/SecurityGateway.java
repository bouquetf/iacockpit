package org.jaalon.iacockpit.gateway;

import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import org.jaalon.iacockpit.core.exception.UnauthorizedException;
import org.jaalon.iacockpit.core.identity.ActorProvider;

@ApplicationScoped
public class SecurityGateway {

    @Inject
    ActorProvider actorProvider;

    @Inject
    AuthorizationService authorizationService;

    /**
     * Enforces authorization for a given resource and operation.
     * Throws UnauthorizedException if the actor is not authorized.
     */
    public void enforce(String resource, String operation) {
        var actor = actorProvider.getCurrentActor();
        if (!authorizationService.isAuthorized(actor, resource, operation)) {
            throw new UnauthorizedException("Actor " + actor.id() + " is not authorized to " + operation + " on " + resource);
        }
    }
}
