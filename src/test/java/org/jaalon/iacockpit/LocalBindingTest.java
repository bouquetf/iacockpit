package org.jaalon.iacockpit;

import static org.junit.jupiter.api.Assertions.assertTrue;

import io.smallrye.config.PropertiesConfigSourceLoader;
import io.smallrye.config.SmallRyeConfigBuilder;
import org.junit.jupiter.api.Test;

class LocalBindingTest {

    @Test
    void devServerDefaultsToLoopback() {
        // Load only the main configuration so test overrides cannot hide a public binding.
        var sources = PropertiesConfigSourceLoader.inFileSystem(
                "src/main/resources/application.properties", 250, getClass().getClassLoader());
        var config = new SmallRyeConfigBuilder().withProfile("dev").withSources(sources).build();
        String host = config.getValue("quarkus.http.host", String.class);

        assertTrue("127.0.0.1".equals(host) || "::1".equals(host), () -> "Expected loopback, got " + host);
    }
}
