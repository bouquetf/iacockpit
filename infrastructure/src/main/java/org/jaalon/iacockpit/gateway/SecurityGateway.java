package org.jaalon.iacockpit.gateway;

import org.jaalon.iacockpit.gateway.policy.Access;
import org.jaalon.iacockpit.gateway.policy.AuthorizationService;
import org.jaalon.iacockpit.gateway.policy.GatewayPolicy;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import org.eclipse.microprofile.config.inject.ConfigProperty;
import jakarta.ws.rs.NotFoundException;
import jakarta.ws.rs.WebApplicationException;
import jakarta.ws.rs.core.Response;
import org.jaalon.iacockpit.core.contract.Revision;
import org.jaalon.iacockpit.core.exception.UnauthorizedException;
import org.jaalon.iacockpit.core.identity.Actor;
import org.jaalon.iacockpit.core.identity.ActorProvider;

import java.util.Optional;
import java.util.UUID;

@ApplicationScoped
public class SecurityGateway {

    @Inject
    ActorProvider actorProvider;

    @Inject
    AuthorizationService authorizationService;

    @ConfigProperty(name = "iacockpit.local-actor.id", defaultValue = "local-admin")
    String chatActor;

    public void requireLocalChat() {
        Actor actor = collection("projects", "read");
        if (!GatewayPolicy.owns(actor, chatActor)) throw denied();
    }

    public Actor collection(String alias, String operation) {
        return enforce(Access.collection(alias, operation), operation);
    }

    public Actor item(String alias, UUID id, String operation) {
        return enforce(Access.item(alias, id, operation), operation);
    }

    private Actor enforce(Optional<Access> resolved, String operation) {
        Access target = resolved.orElseThrow(SecurityGateway::denied);
        Actor actor;
        boolean allowed;
        try {
            actor = actorProvider.getCurrentActor();
            allowed = actor != null && authorizationService.isAuthorized(actor, target, operation);
        } catch (RuntimeException unavailable) {
            throw new WebApplicationException(unavailable, Response.Status.SERVICE_UNAVAILABLE);
        }
        if (actor == null) throw denied();
        if (!allowed) {
            String resource = target.kind().name().toLowerCase(java.util.Locale.ROOT);
            throw new UnauthorizedException("Actor " + actor.id() + " is not authorized to " + operation + " on " + resource);
        }
        return actor;
    }

    private static UnauthorizedException denied() {
        return new UnauthorizedException("Actor is not authorized");
    }

    public void requireOwner(Actor actor, String ownerId) {
        if (!GatewayPolicy.owns(actor, ownerId)) throw new NotFoundException();
    }

    public void requireCurrent(Long expected, long current) {
        if (expected == null) throw new WebApplicationException("If-Match is required", 428);
        if (!GatewayPolicy.matches(new Revision(expected), new Revision(current))) {
            throw new WebApplicationException(conflict(current));
        }
    }

    public static Response conflict(long current) {
        return Response.status(Response.Status.PRECONDITION_FAILED).tag(Long.toString(current)).build();
    }
}
