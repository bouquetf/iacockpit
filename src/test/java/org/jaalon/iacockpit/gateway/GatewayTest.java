package org.jaalon.iacockpit.gateway;

import io.quarkus.test.InjectMock;
import io.quarkus.test.junit.QuarkusTest;
import org.junit.jupiter.api.Test;

import static io.restassured.RestAssured.given;
import static org.hamcrest.CoreMatchers.containsString;
import static org.hamcrest.CoreMatchers.is;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.when;

@QuarkusTest
public class GatewayTest {

    @InjectMock
    AuthorizationService authorizationService;

    @Test
    public void testGatewayDeniesWhenNotAuthorized() {
        when(authorizationService.isAuthorized(any(), anyString(), anyString())).thenReturn(false);

        given()
          .when().get("/test/gateway")
          .then()
             .statusCode(403)
             .contentType("application/problem+json")
             .body("detail", containsString("is not authorized"));
    }

    @Test
    public void testGatewayAllowsWhenAuthorized() {
        when(authorizationService.isAuthorized(any(), anyString(), anyString())).thenReturn(true);

        given()
          .when().get("/test/gateway")
          .then()
             .statusCode(200)
             .body(is("ok"));
    }
}
