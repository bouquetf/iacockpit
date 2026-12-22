package org.jaalon.iacockpit.gateway;

import org.jaalon.iacockpit.core.identity.Actor;

public interface AuthorizationService {
    boolean isAuthorized(Actor actor, String resource, String operation);
}
