package org.jaalon.iacockpit.gateway;

import jakarta.annotation.Priority;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.enterprise.inject.Alternative;
import org.jaalon.iacockpit.core.identity.Actor;
import org.jaalon.iacockpit.gateway.policy.Access;

import java.nio.file.Files;
import java.nio.file.Path;

@Alternative
@Priority(1)
@ApplicationScoped
public class OutageAuthorizationService extends DenyAllAuthorizationService {
    @Override
    public boolean isAuthorized(Actor actor, Access target, String operation) {
        if (Files.exists(Path.of("/faults/gateway-down"))) {
            throw new IllegalStateException("Authorization unavailable");
        }
        if (target instanceof Access.Item item && Files.exists(Path.of("/faults/deny-" + item.resource().id()))) {
            return false;
        }
        return super.isAuthorized(actor, target, operation);
    }
}
