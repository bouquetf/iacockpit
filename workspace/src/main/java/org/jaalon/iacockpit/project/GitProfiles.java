package org.jaalon.iacockpit.project;

import jakarta.enterprise.context.ApplicationScoped;
import java.io.IOException;
import java.nio.file.Path;
import java.util.Optional;
import java.util.concurrent.TimeUnit;
import org.eclipse.microprofile.config.inject.ConfigProperty;
import jakarta.inject.Inject;

@ApplicationScoped
public class GitProfiles {
    @Inject
    @ConfigProperty(name = "iacockpit.profiles.repository")
    Optional<Path> repository;

    byte[] read(String revision) throws IOException {
        Path directory = repository.filter(Path::isAbsolute).orElseThrow(IOException::new);
        // Use an explicit Git directory to prevent discovery in parent repositories.
        String type = new String(run(directory, "-t", revision), java.nio.charset.StandardCharsets.US_ASCII);
        if (!"commit".equals(type.strip())) throw new IllegalArgumentException();
        return run(directory, "blob", revision + ":profile.yaml");
    }

    private byte[] run(Path directory, String operation, String object) throws IOException {
        ProcessBuilder command = new ProcessBuilder("git", "--no-replace-objects", "--git-dir=" + directory,
            "cat-file", operation, object).redirectError(ProcessBuilder.Redirect.DISCARD);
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
