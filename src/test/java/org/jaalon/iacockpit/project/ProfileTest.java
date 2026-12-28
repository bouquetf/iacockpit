package org.jaalon.iacockpit.project;

import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.ws.rs.BadRequestException;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import static org.junit.jupiter.api.Assertions.*;

class ProfileTest {
    private static String example() throws IOException {
        try (var stream = ProfileTest.class.getResourceAsStream("/profile.yaml")) {
            return new String(stream.readAllBytes(), StandardCharsets.UTF_8);
        }
    }

    @ParameterizedTest
    @CsvSource({
        "skill:,missing:",
        "local-chat,external",
        "model-reviewer,model-designer",
        "resource: project,resource: private",
        "harness: local,harness: shell",
        "input: proposal,input: brief",
        "output: review,output: proposal",
        "capability: verify,capability: propose",
        "human-approval,automatic",
        "verification,unknown"
    })
    void rejectsIncompleteOrIncompatibleDefinitions(String from, String to) throws Exception {
        byte[] yaml = example().replace(from, to).getBytes(StandardCharsets.UTF_8);
        assertThrows(IllegalArgumentException.class, () -> ProfileManifest.parse(yaml));
    }

    @Test
    void rejectsDuplicateKeysAndOversizedDocuments() throws Exception {
        byte[] duplicate = (example() + "\nreview: advisory").getBytes(StandardCharsets.UTF_8);
        assertThrows(IllegalArgumentException.class, () -> ProfileManifest.parse(duplicate));
        assertThrows(IllegalArgumentException.class, () -> ProfileManifest.parse(new byte[16385]));
    }

    @Test
    void filtersBeforeSelectionAndDoesNotExposeRejectedDefinitions() throws Exception {
        UUID project = UUID.randomUUID();
        String common = "1".repeat(40);
        String scoped = "2".repeat(40);
        String broken = "3".repeat(40);
        var catalog = new ProfileCatalog();
        catalog.revisions = Optional.of(List.of(common, scoped, broken, "HEAD"));
        catalog.git = new GitProfiles() {
            @Override
            byte[] read(String revision) throws IOException {
                String manifest = revision.equals(broken) ? "secret: canary" : example();
                if (revision.equals(scoped)) manifest += "\nprojectId: " + project;
                return manifest.getBytes(StandardCharsets.UTF_8);
            }
        };
        var first = catalog.require(common, null);
        var second = catalog.require(scoped, project);
        assertEquals("model-designer", first.manifest().proposer().id());
        assertEquals("model-reviewer", second.manifest().verifier().id());
        assertEquals(List.of(first, second), catalog.list(project).profiles());
        assertEquals(List.of(first), catalog.list(UUID.randomUUID()).profiles());
        assertEquals(List.of(first), catalog.list(null).profiles());
        assertTrue(catalog.list(project).rejected());
        assertFalse(catalog.list(project).toString().contains("canary"));
        for (String invalid : List.of("HEAD", scoped, broken, "4".repeat(40))) {
            assertThrows(BadRequestException.class, () -> catalog.require(invalid, null));
        }
    }

    @Test
    void keepsPreMigrationCommandFingerprints() throws Exception {
        var request = new ProjectCreateRequest("A", null);
        assertEquals("ProjectCreateRequest[name=A, description=null]", request.toString());
        var mapper = new ObjectMapper();
        assertFalse(mapper.valueToTree(request).has("profileRevision"));
        assertFalse(mapper.valueToTree(new ProjectPatchRequest(null, null, null)).has("profileRevision"));
        assertTrue(mapper.valueToTree(new ProjectCreateRequest("A", null, "1".repeat(40))).has("profileRevision"));
    }
}
