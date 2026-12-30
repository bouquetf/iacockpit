package org.jaalon.iacockpit.project;

import jakarta.enterprise.inject.Vetoed;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.TimeUnit;
import java.util.stream.IntStream;

import static java.nio.charset.StandardCharsets.UTF_8;

// Build Git objects directly in an isolated bare repository, without an index or checkout.
@Vetoed
final class InstructionRepository extends GitProfiles {
    final List<String> reads = Collections.synchronizedList(new ArrayList<>());
    final String first;
    final String second;
    final String legacy;
    private final String base;
    boolean advanceDuringRead;

    InstructionRepository(Path temporary) throws IOException {
        repository = Optional.of(Files.createDirectory(temporary.resolve("iac036")));
        git("", "init", "--bare", "--quiet", "--initial-branch=iac036", "--object-format=sha1", "--template=");
        String profile;
        try (var input = getClass().getResourceAsStream("/profile.yaml")) {
            profile = new String(input.readAllBytes(), UTF_8);
        }
        base = file("profile.yaml", profile);
        legacy = revision("legacy", tree(base));
        first = revision("first", tree(base, directory("skills", tree(skill("modeling", "A"), skill("verification", "A")))));
        second = revision("second", tree(file("profile.yaml", profile.replace("required", "advisory")),
            directory("skills", tree(skill("modeling", "B"), skill("verification", "B")))));
        git("", "update-ref", "refs/heads/iac036", first);
    }

    @Override
    byte[] regularFile(String revision, String path) throws IOException {
        reads.add(revision + ":" + path);
        byte[] content = super.regularFile(revision, path);
        if (advanceDuringRead && path.equals("skills/modeling/rules/required.md")) {
            advanceDuringRead = false;
            git("", "update-ref", "refs/heads/iac036", second, first);
        }
        return content;
    }

    String head() throws IOException {
        return git("", "rev-parse", "HEAD");
    }

    String revisionWithProfileMode(String mode) throws IOException {
        return revision("profile-" + mode, tree(base.replaceFirst("^100644", mode)));
    }

    String profileEntry(String revision) throws IOException {
        return git("", "ls-tree", revision, "--", "profile.yaml");
    }

    static List<String> references(int count) {
        return IntStream.rangeClosed(1, count).mapToObj(index -> "note-" + index + ".md").toList();
    }

    String revisionWithReferences(List<String> references) throws IOException {
        var entries = new ArrayList<String>();
        for (String path : references) entries.add(file(path, "Content of " + path));
        String modeling = skill("modeling", "C", references, tree(entries.toArray(String[]::new)));
        return revision("references", tree(base, directory("skills", tree(modeling))));
    }

    private String skill(String name, String version) throws IOException {
        String link = "120000 blob " + git("start.md", "hash-object", "-w", "--stdin") + "\tlink.md\0";
        return skill(name, version, List.of("start.md", "end.md", "link.md", "missing.md"),
            tree(file("start.md", "Start " + version), file("end.md", "End " + version), link));
    }

    private String skill(String name, String version, List<String> references, String files) throws IOException {
        String marker = "private-marker-" + version;
        return directory(name, tree(
            file("instructions.yaml", """
                rules: [required]
                prompt: brief
                references: [%s]
                """.formatted(String.join(", ", references))),
            file("SKILL.md", "---\nname: " + name + "\ndescription: Example\n---\n" + marker),
            directory("rules", tree(file("required.md", "Rule " + version))),
            directory("prompts", tree(file("brief.md", "Prompt " + version))),
            directory("references", files)));
    }

    private String revision(String label, String tree) throws IOException {
        String revision = git("", "commit-tree", tree, "-m", "Synthetic " + label);
        git("", "update-ref", "refs/tags/iac036-" + label, revision);
        return revision;
    }

    private String tree(String... entries) throws IOException {
        return git(String.join("", entries), "mktree", "-z");
    }

    private String file(String path, String content) throws IOException {
        return "100644 blob " + git(content, "hash-object", "-w", "--stdin") + "\t" + path + "\0";
    }

    private String directory(String name, String tree) {
        return "040000 tree " + tree + "\t" + name + "\0";
    }

    private String git(String input, String... arguments) throws IOException {
        var command = new ProcessBuilder("git").directory(repository.orElseThrow().toFile())
            .redirectError(ProcessBuilder.Redirect.DISCARD);
        command.command().addAll(List.of(arguments));
        var env = command.environment();
        env.keySet().removeIf(key -> key.startsWith("GIT_"));
        env.putAll(Map.of("GIT_CONFIG_GLOBAL", System.getProperty("os.name").startsWith("Windows") ? "NUL" : "/dev/null",
            "GIT_CONFIG_NOSYSTEM", "1", "GIT_AUTHOR_NAME", "Fixture", "GIT_COMMITTER_NAME", "Fixture",
            "GIT_AUTHOR_EMAIL", "fixture@example.invalid", "GIT_COMMITTER_EMAIL", "fixture@example.invalid"));
        Process process = command.start();
        try {
            try (var stream = process.getOutputStream()) {
                stream.write(input.getBytes(UTF_8));
            }
            if (!process.waitFor(10, TimeUnit.SECONDS) || process.exitValue() != 0) {
                throw new IOException("Synthetic Git command failed: " + arguments[0]);
            }
            try (var stream = process.getInputStream()) {
                return new String(stream.readNBytes(128), UTF_8).strip();
            }
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IOException(interrupted);
        } finally {
            process.destroyForcibly();
        }
    }
}
