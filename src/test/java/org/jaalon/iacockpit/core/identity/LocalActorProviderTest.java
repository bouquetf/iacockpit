package org.jaalon.iacockpit.core.identity;

import io.quarkus.test.junit.QuarkusTest;
import jakarta.inject.Inject;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.assertEquals;

@QuarkusTest
public class LocalActorProviderTest {

    @Inject
    ActorProvider actorProvider;

    @Test
    public void testConfiguredActor() {
        Actor actor = actorProvider.getCurrentActor();
        assertEquals("local-admin", actor.id());
        assertEquals("Local Administrator", actor.name());
    }
}
