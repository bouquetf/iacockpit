package org.jaalon.iacockpit.core.identity;

import jakarta.enterprise.context.ApplicationScoped;
import jakarta.enterprise.inject.Default;
import org.eclipse.microprofile.config.inject.ConfigProperty;

@ApplicationScoped
@Default
public class LocalActorProvider implements ActorProvider {

    @ConfigProperty(name = "iacockpit.local-actor.id", defaultValue = "local-user")
    String actorId;

    @ConfigProperty(name = "iacockpit.local-actor.name", defaultValue = "Local User")
    String actorName;

    @Override
    public Actor getCurrentActor() {
        return new Actor(actorId, actorName);
    }
}
