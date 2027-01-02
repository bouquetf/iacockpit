package org.jaalon.iacockpit.project;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.networknt.schema.Schema;
import com.networknt.schema.SchemaRegistry;
import com.networknt.schema.dialect.Dialects;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;
import org.jaalon.iacockpit.project.InstructionService.Context;
import org.jaalon.iacockpit.project.InstructionService.Document;
import org.jaalon.iacockpit.project.InstructionService.Journal;

final class InstructionPackage {
    private static final ObjectMapper MAPPER = new ObjectMapper();
    private static final Schema SCHEMA = SchemaRegistry.withDialect(Dialects.getDraft202012())
        .getSchema(InstructionPackage.class.getResourceAsStream("/instructions.schema.json"));
    private static final Pattern PATH = Pattern.compile("[A-Za-z0-9_-]+(?:[./][A-Za-z0-9_-]+)*");
    private static final Pattern HEADER = Pattern.compile("\\A---\\r?\\n(.*?)\\r?\\n---\\r?\\n", Pattern.DOTALL);

    private record Manifest(List<String> rules, String prompt, List<String> references) {}

    private final GitProfiles git;
    private final String revision;
    private final String step;
    private final ProjectProfile.Agent agent;
    private final String root;

    InstructionPackage(GitProfiles git, ProjectProfile profile, String step) {
        this.git = git;
        this.step = step;
        revision = profile.revision();
        agent = switch (step) {
            case "proposal" -> profile.manifest().proposer();
            case "verification" -> profile.manifest().verifier();
            default -> throw new IllegalArgumentException();
        };
        root = "skills/" + agent.skill() + "/";
    }

    Context load(List<String> requested) throws IOException {
        validate(requested);
        var manifest = manifest(read("instructions.yaml"));
        if (!manifest.references().containsAll(requested)) throw new IllegalArgumentException();

        List<Document> documents = new ArrayList<>();
        for (String rule : manifest.rules()) documents.add(read("rules/" + rule + ".md"));
        documents.add(read("prompts/" + manifest.prompt() + ".md"));
        Document procedure = read("SKILL.md");
        checkHeader(procedure.text());
        documents.add(procedure);
        for (String path : requested) documents.add(read("references/" + path));

        List<String> reads = new ArrayList<>(List.of("profile.yaml", root + "instructions.yaml"));
        documents.forEach(document -> reads.add(document.path()));
        return new Context(new Journal(revision, step, agent.id(), agent.skill(), reads), documents);
    }

    private Document read(String relative) throws IOException {
        String path = root + relative;
        byte[] bytes = git.regularFile(revision, path);
        if (bytes.length > ProfileManifest.LIMIT) throw new IllegalArgumentException();
        String text = StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(bytes)).toString();
        if (text.isBlank() || text.chars().anyMatch(c -> Character.isISOControl(c)
                && c != '\n' && c != '\r' && c != '\t')) throw new IllegalArgumentException();
        return new Document(path, text);
    }

    private static Manifest manifest(Document file) {
        try {
            Object value = ProfileManifest.yaml().load(file.text());
            if (!(value instanceof Map<?, ?> fields) || !(fields.get("prompt") instanceof String)
                    || !strings(fields.get("rules")) || !strings(fields.get("references"))) {
                throw new IllegalArgumentException();
            }
            var node = MAPPER.valueToTree(fields);
            if (!SCHEMA.validate(node).isEmpty()) throw new IllegalArgumentException();
            var manifest = MAPPER.convertValue(fields, Manifest.class);
            validate(manifest.references());
            return manifest;
        } catch (RuntimeException invalid) {
            throw new IllegalArgumentException("Invalid instruction manifest");
        }
    }

    private static boolean strings(Object field) {
        return field instanceof List<?> list && list.stream().allMatch(String.class::isInstance);
    }

    private static void validate(List<String> references) {
        if (references == null || references.size() > 16 || new HashSet<>(references).size() != references.size()) {
            throw new IllegalArgumentException();
        }
        for (String path : references) {
            if (path == null || path.length() > 255 || !PATH.matcher(path).matches()) {
                throw new IllegalArgumentException();
            }
        }
    }

    private void checkHeader(String text) {
        var header = HEADER.matcher(text);
        if (!header.find() || text.substring(header.end()).isBlank()) throw new IllegalArgumentException();
        try {
            Object value = ProfileManifest.yaml().load(header.group(1));
            if (!(value instanceof Map<?, ?> fields) || !agent.skill().equals(fields.get("name"))
                    || !(fields.get("description") instanceof String description) || description.isBlank()) {
                throw new IllegalArgumentException();
            }
        } catch (RuntimeException invalid) {
            throw new IllegalArgumentException("Invalid procedure header");
        }
    }
}
