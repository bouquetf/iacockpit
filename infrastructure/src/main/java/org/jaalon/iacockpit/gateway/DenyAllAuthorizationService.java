package org.jaalon.iacockpit.gateway;

import org.jaalon.iacockpit.gateway.policy.Access;
import org.jaalon.iacockpit.gateway.policy.AuthorizationService;
import org.jaalon.iacockpit.gateway.policy.GatewayPolicy;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.enterprise.inject.Default;
import org.jaalon.iacockpit.core.identity.Actor;

@ApplicationScoped
@Default
public class DenyAllAuthorizationService implements AuthorizationService {

    @org.eclipse.microprofile.config.inject.ConfigProperty(name = "iacockpit.local-actor.id", defaultValue = "local-admin")
    String localActorId;

    @Override
    public boolean isAuthorized(Actor actor, Access target, String operation) {
        return GatewayPolicy.permits(actor, localActorId, target, operation);
    }
}
