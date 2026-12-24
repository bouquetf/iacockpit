package org.jaalon.iacockpit.gateway;

import org.jaalon.iacockpit.gateway.policy.AuthorizationService;
import io.quarkus.test.InjectMock;
import io.quarkus.arc.ClientProxy;
import io.quarkus.test.junit.QuarkusMock;
import jakarta.inject.Inject;
import org.jaalon.iacockpit.action.ActionRepository;
import org.jaalon.iacockpit.project.ProjectRepository;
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

    @Inject
    ActionRepository actions;

    @Inject
    ProjectRepository projects;

    static <T> T installSpy(T bean) {
        T spy = org.mockito.Mockito.spy(ClientProxy.unwrap(bean));
        QuarkusMock.installMockForInstance(spy, bean);
        return spy;
    }

    @Test
    void outageClosesBothReadPathsAndWrites() {
        var actionSpy = installSpy(actions);
        var projectSpy = installSpy(projects);
        when(authorizationService.isAuthorized(any(), any(), anyString()))
            .thenThrow(new IllegalStateException("Private detail"));
        String id = java.util.UUID.randomUUID().toString();
        String action = "/api/v1/actions/" + id;
        given().get("/api/v1/projects").then().statusCode(503).body(is(""));
        given().get("/api/v1/projects/" + id).then().statusCode(503).body(is(""));
        given().get(action).then().statusCode(503).body(is(""));
        given().get("/api/v1/projects/" + id + "/actions").then().statusCode(503).body(is(""));
        given().header("If-Match", "7").header("Idempotency-Key", id)
            .contentType("application/json").body(java.util.Map.of("title", "Private"))
            .patch(action).then().statusCode(503).body(is(""));
        org.mockito.Mockito.verifyNoInteractions(actionSpy, projectSpy);
    }

    @Inject
    SecurityGateway gateway;

    @Test
    void unknownAliasesCannotReachEvenAPermissiveAdapter() {
        var actionSpy = installSpy(actions);
        var projectSpy = installSpy(projects);
        org.junit.jupiter.api.Assertions.assertThrows(org.jaalon.iacockpit.core.exception.UnauthorizedException.class,
            () -> gateway.item("unknown", java.util.UUID.randomUUID(), "read"));
        org.mockito.Mockito.verifyNoInteractions(authorizationService, actionSpy, projectSpy);
    }

    @Test
    public void testGatewayDeniesWhenNotAuthorized() {
        when(authorizationService.isAuthorized(any(), any(), anyString())).thenReturn(false);

        given()
          .when().get("/test/gateway")
          .then()
             .statusCode(403)
             .contentType("application/problem+json")
             .body("detail", containsString("is not authorized"));
    }

    @Test
    public void testGatewayAllowsWhenAuthorized() {
        when(authorizationService.isAuthorized(any(), any(), anyString())).thenReturn(true);

        given()
          .when().get("/test/gateway")
          .then()
             .statusCode(200)
             .body(is("ok"));
    }
}
