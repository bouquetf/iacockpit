package org.jaalon.iacockpit.project;

import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import static java.nio.charset.StandardCharsets.UTF_8;
import static org.junit.jupiter.api.Assertions.*;

class InstructionTest {
    private static final String SHA = "a".repeat(40);
    private static final String MANIFEST = """
        rules: [ownership, review]
        prompt: propose
        references: [guide/start.md, extra.md]
        """;
    private static final String SKILL = "---\r\nname: modeling\r\ndescription: Model\r\n---\r\nSee [extra](extra.md)";
    private final Map<String, byte[]> files = new HashMap<>();
    private final List<String> reads = new ArrayList<>();
    private final GitProfiles git = new GitProfiles() {
        @Override
        byte[] regularFile(String revision, String path) throws IOException {
            assertEquals(SHA, revision);
            assertTrue(path.startsWith("skills/modeling/"));
            String relative = path.substring("skills/modeling/".length());
            reads.add(relative);
            if (!files.containsKey(relative)) throw new IOException("private-marker");
            return files.get(relative);
        }
    };
    private ProjectProfile profile;
    private InstructionPackage instructions;

    @BeforeEach
    void configure() throws IOException {
        try (var stream = getClass().getResourceAsStream("/profile.yaml")) {
            profile = new ProjectProfile(SHA, ProfileManifest.parse(stream.readAllBytes()));
        }
        instructions = new InstructionPackage(git, profile, "proposal");
        files.put("instructions.yaml", MANIFEST.getBytes(UTF_8));
        files.put("rules/ownership.md", "Owner".getBytes(UTF_8));
        files.put("rules/review.md", "Review".getBytes(UTF_8));
        files.put("prompts/propose.md", "Propose".getBytes(UTF_8));
        files.put("SKILL.md", SKILL.getBytes(UTF_8));
        files.put("references/guide/start.md", "private-marker".getBytes(UTF_8));
    }

    @Test
    void readsOnlyRequestedFilesInOrderAndKeepsContentOutOfMetadata() throws IOException {
        var result = instructions.load(List.of("guide/start.md"));
        assertEquals(List.of("instructions.yaml", "rules/ownership.md", "rules/review.md",
            "prompts/propose.md", "SKILL.md", "references/guide/start.md"), reads);
        assertEquals(List.of("Owner", "Review", "Propose", SKILL, "private-marker"),
            result.documents().stream().map(InstructionService.Document::text).toList());
        assertEquals("model-designer", result.journal().agent());
        assertEquals(List.of("guide/start.md"), result.journal().references());
        assertFalse(result.toString().contains("private-marker"));
        assertThrows(UnsupportedOperationException.class, () -> result.journal().reads().clear());
        assertThrows(UnsupportedOperationException.class, () -> result.documents().clear());
    }

    @Test
    void acceptsSixteenRequestedReferencesInReverseManifestOrder() throws IOException {
        var declared = InstructionRepository.references(16);
        declareReferences(declared);
        var request = declared.reversed();
        var result = instructions.load(request);
        var expected = new ArrayList<>(List.of("instructions.yaml", "rules/ownership.md", "rules/review.md",
            "prompts/propose.md", "SKILL.md"));
        for (String path : request) expected.add("references/" + path);
        assertEquals(expected, reads);
        assertEquals(request, result.journal().references());
        assertEquals(request, result.documents().stream().skip(4).map(InstructionService.Document::text).toList());
    }

    @Test
    void rejectsSeventeenRequestedReferencesBeforeReadingTheManifest() {
        declareReferences(InstructionRepository.references(16));
        var request = InstructionRepository.references(17);
        assertThrows(IllegalArgumentException.class, () -> instructions.load(request));
        assertTrue(reads.isEmpty());
    }

    @Test
    void rejectsSeventeenDeclaredReferencesEvenWhenOnlyOneIsRequested() throws IOException {
        var declared = InstructionRepository.references(17);
        var request = List.of(declared.getFirst());
        declareReferences(declared.subList(0, 16));
        assertEquals(request, instructions.load(request).journal().references());
        reads.clear();
        declareReferences(declared);
        assertThrows(IllegalArgumentException.class, () -> instructions.load(request));
        assertEquals(List.of("instructions.yaml"), reads);
    }

    private void declareReferences(List<String> declared) {
        String manifest = MANIFEST.replace("guide/start.md, extra.md", String.join(", ", declared));
        files.put("instructions.yaml", manifest.getBytes(UTF_8));
        for (String path : declared) files.put("references/" + path, path.getBytes(UTF_8));
    }

    @Test
    void schemaLimitsReferencesToSixteenItems() throws IOException {
        try (var stream = InstructionPackage.class.getResourceAsStream("/instructions.schema.json")) {
            var schema = new ObjectMapper().readTree(stream);
            assertEquals(16, schema.at("/properties/references/maxItems").numberValue());
        }
    }

    @Test
    void rejectsUnknownStepsAndDuplicateOrUnlistedRequestsBeforeDocumentReads() {
        assertThrows(IllegalArgumentException.class, () -> new InstructionPackage(git, profile, "publication"));
        assertThrows(IllegalArgumentException.class, () -> instructions.load(List.of("extra.md", "extra.md")));
        assertThrows(IllegalArgumentException.class, () -> instructions.load(List.of("file\0.md")));
        assertTrue(reads.isEmpty());
        assertThrows(IllegalArgumentException.class, () -> instructions.load(List.of("missing.md")));
        assertEquals(List.of("instructions.yaml"), reads);
    }

    @ParameterizedTest
    @ValueSource(strings = {"", "..", "../other.md", "/absolute", "C:/file", "a\\b", "a//b", "a/./b",
        "a/../b", "a.", "a%2fb", "a:stream", "*.md", "a\nb"})
    void rejectsAmbiguousPaths(String path) {
        assertThrows(IllegalArgumentException.class, () -> instructions.load(List.of(path)));
        assertTrue(reads.isEmpty());
    }

    @Test
    void rejectsIncompatibleManifestsWithoutReadingTheProcedure() {
        for (String invalid : List.of(MANIFEST + "prompt: duplicate", MANIFEST + "other: ignored",
                MANIFEST.replace("propose", "../other"), MANIFEST.replace("review", "ownership"),
                MANIFEST.replace("ownership, review", ""), MANIFEST.replace("extra.md", "../other"),
                MANIFEST.replace("extra.md", "guide/start.md"), MANIFEST.replace("guide/start.md", "true"),
                MANIFEST.replace("ownership, review", "a,b,c,d,e,f,g,h,i"),
                MANIFEST.replace("guide/start.md, extra.md", "a,b,c,d,e,f,g,h,i,j,k,l,m,n,o,p,q"))) {
            files.put("instructions.yaml", invalid.getBytes(UTF_8));
            assertThrows(IllegalArgumentException.class, () -> instructions.load(List.of()));
        }
        assertTrue(reads.stream().allMatch("instructions.yaml"::equals));
    }

    @Test
    void requiresAnIdentifiedProcedureWithDescriptionAndBody() {
        for (String invalid : List.of("No header", SKILL.replace("modeling", "verification"),
                SKILL.replace("description", "other"), SKILL.replace("Model", "''"),
                SKILL.substring(0, SKILL.indexOf("See")))) {
            files.put("SKILL.md", invalid.getBytes(UTF_8));
            assertThrows(IllegalArgumentException.class, () -> instructions.load(List.of()));
        }
    }

    @Test
    void acceptsBoundedTextAndRejectsOversizedBinaryOrMissingFiles() throws IOException {
        String path = "references/guide/start.md";
        var requested = List.of("guide/start.md");
        files.put(path, "x".repeat(16384).getBytes(UTF_8));
        assertEquals(16384, instructions.load(requested).documents().getLast().text().length());
        files.put(path, "x".repeat(16385).getBytes(UTF_8));
        assertThrows(IllegalArgumentException.class, () -> instructions.load(requested));
        files.put(path, new byte[] {0, 1});
        assertThrows(IllegalArgumentException.class, () -> instructions.load(requested));
        files.put(path, new byte[] {(byte) 0xff});
        assertThrows(IOException.class, () -> instructions.load(requested));
        files.remove(path);
        assertThrows(IOException.class, () -> instructions.load(requested));
    }
}
