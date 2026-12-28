package org.jaalon.iacockpit.core;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class TestDeploymentTest {
    @Test
    void labelsTheServedPageAndRejectsMarkupInDeploymentValues() {
        String page = "<title>iaCockpit</title><body><div id=\"root\"></div></body>";
        String attempt = "a".repeat(32);
        String revision = "b".repeat(40);
        String digest = "c".repeat(64);
        String result = TestDeployment.render(page, attempt, revision, digest);
        assertTrue(result.contains("<title>TEST"));
        assertTrue(result.contains("<strong>TEST</strong> · Attempt " + attempt
                + " · SHA " + revision + " · Package " + digest));
        assertTrue(result.contains("<div id=\"root\">"));
        assertThrows(IllegalArgumentException.class,
                () -> TestDeployment.render(page, "<script>", revision, digest));
    }
}
