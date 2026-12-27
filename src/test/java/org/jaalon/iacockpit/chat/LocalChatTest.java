package org.jaalon.iacockpit.chat;

import io.quarkus.test.InjectMock;
import io.quarkus.test.common.QuarkusTestResource;
import io.quarkus.test.junit.QuarkusTest;
import io.restassured.response.ValidatableResponse;
import org.eclipse.microprofile.config.ConfigProvider;
import org.jaalon.iacockpit.core.identity.Actor;
import org.jaalon.iacockpit.core.identity.ActorProvider;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.Map;
import java.util.concurrent.Executors;

import static io.restassured.RestAssured.given;
import static org.hamcrest.CoreMatchers.is;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.mockito.Mockito.when;

@QuarkusTest
@QuarkusTestResource(value = LocalChatRunner.class, restrictToAnnotatedClass = true)
class LocalChatTest {
    @InjectMock
    ActorProvider actors;

    private int port;

    @BeforeEach
    void setUp() {
        port = ConfigProvider.getConfig().getValue(LocalChatRunner.PORT_PROPERTY, Integer.class);
        when(actors.getCurrentActor()).thenReturn(new Actor("local-admin", "Local"));
    }

    private int calls() {
        return Integer.parseInt(given().get("http://127.0.0.1:" + port + "/count").asString());
    }

    private ValidatableResponse send(String message) {
        return given().contentType("application/json").body(Map.of("message", message))
            .post("/api/v1/local-chat").then();
    }

    @Test
    void rejectsBlankMessages() {
        int before = calls();
        send(" ").statusCode(400);
        send("a".repeat(4097)).statusCode(400);
        assertEquals(before, calls());
    }

    @Test
    void deniesOtherActorsBeforeContactingRunner() {
        int before = calls();
        when(actors.getCurrentActor()).thenReturn(new Actor("other", "Other"));
        send("PrivateChatSentinel034").statusCode(403).body(is(""));
        assertEquals(before, calls());
    }

    @Test
    void ignoresClientSuppliedDestinationsAndModels() {
        int before = calls();
        given().contentType("application/json").body(Map.of("message", "Élodie", "model", "other",
            "url", "http://127.0.0.1:" + port + "/forbidden"))
            .post("/api/v1/local-chat").then().statusCode(200).header("Cache-Control", "no-store")
            .body("model", is("ai/qwen3-coder:latest"), "answer", is("Bonjour Élodie"));
        assertEquals(before + 1, calls());
    }

    @ParameterizedTest
    @ValueSource(strings = {"offline", "failure", "slow", "redirect", "broken"})
    void doesNotRetryOrFollowRedirectsAndRecovers(String scenario) {
        int before = calls();
        send(scenario).statusCode(503).body(is(""));
        assertEquals(before + 1, calls());
        given().get("/api/v1/projects").then().statusCode(200);
        send("PrivateChatSentinel034").statusCode(200);
        assertEquals(before + 2, calls());
    }

    @Test
    void simultaneousRequestsKeepTheirOwnAnswers() throws Exception {
        int before = calls();
        try (var pool = Executors.newVirtualThreadPerTaskExecutor()) {
            var first = pool.submit(() -> send("parallel A"));
            var second = pool.submit(() -> send("parallel B"));
            first.get().statusCode(200).body("answer", is("Bonjour parallel A"));
            second.get().statusCode(200).body("answer", is("Bonjour parallel B"));
        }
        assertEquals(before + 2, calls());
    }

    @Test
    void disabledRunnerMakesNoRequests() {
        int before = calls();
        assertNull(new ModelRunner(false, "unused", false, port, 500).ask("test"));
        assertEquals(before, calls());
    }
}
