package org.jaalon.iacockpit.core;

import io.vertx.ext.web.Router;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.enterprise.event.Observes;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Objects;

/** Render the deployment identity only when started by the local TEST launcher. */
@ApplicationScoped
public class TestDeployment {
    void register(@Observes Router router) throws IOException {
        String attempt = System.getenv("IACOCKPIT_TEST_ATTEMPT");
        if (attempt == null) return;
        String revision = System.getenv("IACOCKPIT_TEST_REVISION");
        String digest = System.getenv("IACOCKPIT_TEST_PACKAGE");
        String page;
        try (var stream = Thread.currentThread().getContextClassLoader()
                .getResourceAsStream("META-INF/resources/index.html")) {
            page = render(new String(Objects.requireNonNull(stream).readAllBytes(), StandardCharsets.UTF_8),
                    attempt, revision, digest);
        }
        for (String path : new String[]{"/", "/index.html"}) {
            router.get(path).handler(context -> context.response()
                    .putHeader("Content-Type", "text/html;charset=UTF-8")
                    .putHeader("Cache-Control", "no-store")
                    .end(page));
        }
    }

    static String render(String html, String attempt, String revision, String digest) {
        if (!attempt.matches("[a-f0-9]{32}") || !revision.matches("[a-f0-9]{40}([a-f0-9]{24})?")
                || !digest.matches("[a-f0-9]{64}") || !html.contains("<body>")) {
            throw new IllegalArgumentException("Invalid TEST deployment");
        }
        String banner = "<div role=\"region\" aria-label=\"Test deployment\" "
                + "style=\"background:#161616;color:white;padding:1rem;overflow-wrap:anywhere\">"
                + "<strong>TEST</strong> · Attempt " + attempt + " · SHA " + revision + " · Package " + digest + "</div>";
        return html.replace("<body>", "<body>" + banner).replace("<title>", "<title>TEST · ");
    }
}
