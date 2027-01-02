package org.jaalon.iacockpit.project;

import jakarta.enterprise.context.ApplicationScoped;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.TimeUnit;
import java.util.regex.Pattern;
import org.eclipse.microprofile.config.inject.ConfigProperty;
import jakarta.inject.Inject;

@ApplicationScoped
public class GitProfiles {
    private static final Pattern REGULAR = Pattern.compile("100(?:644|755) blob ([0-9a-f]{40})\t([^\0]+)\0");

    @Inject
    @ConfigProperty(name = "iacockpit.profiles.repository")
    Optional<Path> repository;

    byte[] read(String revision) throws IOException {
        Path directory = repository.filter(Path::isAbsolute).orElseThrow(IOException::new);
        // Use an explicit Git directory to prevent discovery in parent repositories.
        String type = new String(run(directory, "cat-file", "-t", revision), StandardCharsets.US_ASCII);
        if (!"commit".equals(type.strip())) throw new IllegalArgumentException();
        return regularFile(revision, "profile.yaml");
    }

    byte[] regularFile(String revision, String path) throws IOException {
        Path directory = repository.filter(Path::isAbsolute).orElseThrow(IOException::new);
        // Inspect only the requested entry. A symlink is also a blob in Git.
        String entry = new String(run(directory, "ls-tree", "-z", revision, "--", path), StandardCharsets.US_ASCII);
        var match = REGULAR.matcher(entry);
        if (!match.matches() || !match.group(2).equals(path)) throw new IllegalArgumentException();
        return run(directory, "cat-file", "blob", match.group(1));
    }

    private byte[] run(Path directory, String... arguments) throws IOException {
        var args = new ArrayList<>(List.of("git", "--no-replace-objects", "--literal-pathspecs", "--git-dir=" + directory));
        args.addAll(List.of(arguments));
        ProcessBuilder command = new ProcessBuilder(args).redirectError(ProcessBuilder.Redirect.DISCARD);
        command.environment().keySet().removeIf(key -> key.startsWith("GIT_"));
        command.environment().put("GIT_ALLOW_PROTOCOL", "");
        command.environment().put("GIT_NO_LAZY_FETCH", "1");
        command.environment().put("GIT_TERMINAL_PROMPT", "0");
        Process process = command.start();
        try (var output = process.getInputStream()) {
            process.onExit().orTimeout(2, TimeUnit.SECONDS).exceptionally(failure -> {
                process.destroyForcibly();
                return process;
            });
            byte[] data = output.readNBytes(ProfileManifest.LIMIT + 1);
            if (data.length > ProfileManifest.LIMIT) throw new IllegalArgumentException();
            if (!process.waitFor(2, TimeUnit.SECONDS)) throw new IOException();
            if (process.exitValue() != 0) throw new IllegalArgumentException();
            return data;
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IOException();
        } finally {
            process.destroyForcibly();
        }
    }
}
