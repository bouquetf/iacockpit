package org.jaalon.iacockpit.gateway.policy;

import org.jaalon.iacockpit.core.identity.Actor;

@FunctionalInterface
public interface AuthorizationService {
    boolean isAuthorized(Actor actor, Access target, String operation);
}
