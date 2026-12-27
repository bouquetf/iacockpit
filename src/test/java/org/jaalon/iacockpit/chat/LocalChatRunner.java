package org.jaalon.iacockpit.chat;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import io.quarkus.test.common.QuarkusTestResourceLifecycleManager;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.net.InetSocketAddress;
import java.util.Map;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

public class LocalChatRunner implements QuarkusTestResourceLifecycleManager {
    static final String PORT_PROPERTY = "iacockpit.chat.port";
    private static final ObjectMapper JSON = new ObjectMapper();
    private final CountDownLatch concurrent = new CountDownLatch(2);
    private final AtomicInteger calls = new AtomicInteger();
    private HttpServer server;

    @Override
    public Map<String, String> start() {
        try {
            server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        } catch (IOException failure) {
            throw new UncheckedIOException(failure);
        }
        server.createContext("/count", exchange -> respond(exchange, 200, calls.get()));
        server.createContext("/", this::handle);
        server.setExecutor(Executors.newVirtualThreadPerTaskExecutor());
        server.start();
        return Map.of(PORT_PROPERTY, Integer.toString(server.getAddress().getPort()),
            "iacockpit.chat.timeout-ms", "2000", "iacockpit.chat.docker", "false",
            "iacockpit.chat.model", "ai/qwen3-coder:latest", "quarkus.http.test-port", "0");
    }

    private void handle(HttpExchange exchange) throws IOException {
        calls.incrementAndGet();
        var body = JSON.readTree(exchange.getRequestBody());
        if (!"POST".equals(exchange.getRequestMethod())
                || !"/engines/v1/chat/completions".equals(exchange.getRequestURI().toString())
                || !"ai/qwen3-coder:latest".equals(body.path("model").asText())
                || !"user".equals(body.at("/messages/0/role").asText())
                || body.path("messages").size() != 1 || body.path("stream").asBoolean(true)) {
            respond(exchange, 400, "Invalid destination or payload");
            return;
        }
        String text = body.at("/messages/0/content").asText();
        try {
            if (text.startsWith("parallel")) {
                concurrent.countDown();
                if (!concurrent.await(1, TimeUnit.SECONDS)) {
                    respond(exchange, 500, "No overlap");
                    return;
                }
            }
            if (text.equals("slow")) Thread.sleep(3000);
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            exchange.close();
            return;
        }
        switch (text) {
            case "redirect" -> {
                exchange.getResponseHeaders().set("Location", "/forbidden");
                respond(exchange, 307, "Redirect");
            }
            case "offline" -> exchange.close();
            case "broken" -> respond(exchange, 200, Map.of());
            case "failure" -> respond(exchange, 500, "PrivateRunnerSentinel034");
            default -> respond(exchange, 200, Map.of("choices", new Object[] {
                Map.of("message", Map.of("content", "Bonjour " + text)) }));
        }
    }

    private static void respond(HttpExchange exchange, int status, Object value) throws IOException {
        try (exchange) {
            byte[] data = JSON.writeValueAsBytes(value);
            exchange.getResponseHeaders().set("Content-Type", "application/json");
            exchange.sendResponseHeaders(status, data.length);
            exchange.getResponseBody().write(data);
        }
    }

    @Override
    public void stop() {
        if (server != null) server.stop(0);
    }
}
