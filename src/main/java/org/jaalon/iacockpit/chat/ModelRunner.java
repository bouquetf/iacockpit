package org.jaalon.iacockpit.chat;

import com.fasterxml.jackson.databind.JsonNode;
import io.quarkus.rest.client.reactive.QuarkusRestClientBuilder;
import io.smallrye.mutiny.Uni;
import jakarta.annotation.PreDestroy;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.POST;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;
import org.eclipse.microprofile.config.inject.ConfigProperty;

import java.net.URI;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.concurrent.TimeUnit;

@ApplicationScoped
class ModelRunner {
    @Path("/engines/v1/chat/completions")
    public interface Client extends AutoCloseable {
        @POST
        @Consumes(MediaType.APPLICATION_JSON)
        @Produces(MediaType.APPLICATION_JSON)
        Uni<JsonNode> complete(Map<String, Object> input);

        @Override
        void close();
    }

    private final String model;
    private final Duration timeout;
    private final Client client;

    ModelRunner(@ConfigProperty(name = "iacockpit.chat.enabled", defaultValue = "true") boolean enabled,
                @ConfigProperty(name = "iacockpit.chat.model", defaultValue = "ai/qwen3-coder:latest") String model,
                @ConfigProperty(name = "iacockpit.chat.docker", defaultValue = "false") boolean docker,
                @ConfigProperty(name = "iacockpit.chat.port", defaultValue = "12434") int port,
                @ConfigProperty(name = "iacockpit.chat.timeout-ms", defaultValue = "90000") int timeoutMs) {
        this.model = model;
        timeout = Duration.ofMillis(Math.clamp(timeoutMs, 100, 120000));
        URI endpoint = URI.create(docker ? "http://model-runner.docker.internal" : "http://127.0.0.1:" + port);
        client = enabled ? QuarkusRestClientBuilder.newBuilder().baseUri(endpoint)
            .followRedirects(false).proxyAddress("none", 0)
            .connectTimeout(2, TimeUnit.SECONDS).readTimeout(timeout.toMillis(), TimeUnit.MILLISECONDS)
            .build(Client.class) : null;
    }

    LocalChatReply ask(String message) {
        if (client == null) return null;
        try {
            JsonNode result = client.complete(Map.of("model", model, "stream", false, "max_tokens", 512,
                "messages", List.of(Map.of("role", "user", "content", message))))
                .await().atMost(timeout);
            String answer = result.at("/choices/0/message/content").textValue();
            if (answer != null && !answer.isBlank() && answer.length() <= 32768) {
                return new LocalChatReply(model, answer);
            }
        } catch (RuntimeException unavailable) {
            // Runner errors can contain private text. Never relay or log them.
        }
        return null;
    }

    @PreDestroy
    void close() {
        if (client != null) client.close();
    }
}
