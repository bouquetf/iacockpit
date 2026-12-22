package org.jaalon.iacockpit.core.identity;

import io.quarkus.test.InjectMock;
import io.quarkus.test.junit.QuarkusTest;
import org.junit.jupiter.api.Test;

import static io.restassured.RestAssured.given;
import static org.hamcrest.CoreMatchers.is;
import static org.mockito.Mockito.when;

@QuarkusTest
public class ActorProviderTest {

    @InjectMock
    ActorProvider actorProvider;

    @Test
    public void testMockedActor() {
        Actor mockActor = new Actor("test-user", "Test User");
        when(actorProvider.getCurrentActor()).thenReturn(mockActor);

        given()
          .when().get("/test/actor")
          .then()
             .statusCode(200)
             .body("id", is("test-user"))
             .body("name", is("Test User"));
    }
}
