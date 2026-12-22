package org.jaalon.iacockpit.gateway;

import jakarta.enterprise.context.ApplicationScoped;
import jakarta.enterprise.inject.Default;
import org.jaalon.iacockpit.core.identity.Actor;

@ApplicationScoped
@Default
public class DenyAllAuthorizationService implements AuthorizationService {

    @org.eclipse.microprofile.config.inject.ConfigProperty(name = "iacockpit.local-actor.id", defaultValue = "local-admin")
    String localActorId;

    @Override
    public boolean isAuthorized(Actor actor, String resource, String operation) {
        if (actor == null || !localActorId.equals(actor.id())) {
            return false;
        }
        return switch (operation) {
            case "read", "create", "update" -> "project".equals(resource) || "action".equals(resource);
            case "link", "unlink" -> "action".equals(resource);
            case null, default -> false;
        };
    }
}
