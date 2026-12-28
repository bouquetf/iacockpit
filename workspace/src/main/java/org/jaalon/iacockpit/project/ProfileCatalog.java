package org.jaalon.iacockpit.project;

import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.ws.rs.BadRequestException;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import org.eclipse.microprofile.config.inject.ConfigProperty;

@ApplicationScoped
public class ProfileCatalog {
    private static final int MAX_REVISIONS = 16;

    @Inject
    @ConfigProperty(name = "iacockpit.profiles.revisions")
    Optional<List<String>> revisions;

    @Inject
    GitProfiles git;

    @org.eclipse.microprofile.openapi.annotations.media.Schema(name = "ProfileChoices")
    public record Result(List<ProjectProfile> profiles, boolean rejected) {}

    Result list(UUID projectId) {
        List<ProjectProfile> profiles = new ArrayList<>();
        List<String> allowed = revisions.orElse(List.of());
        if (allowed.size() > MAX_REVISIONS) return new Result(profiles, true);
        boolean rejected = false;
        for (String revision : allowed.stream().distinct().toList()) {
            try {
                ProjectProfile profile = resolve(revision);
                if (matches(profile, projectId)) profiles.add(profile);
            } catch (IllegalArgumentException invalid) {
                rejected = true;
            } catch (IOException unavailable) {
                return new Result(profiles, true);
            }
        }
        return new Result(profiles, rejected);
    }

    ProjectProfile require(String revision, UUID projectId) {
        List<String> allowed = revisions.orElse(List.of());
        if (allowed.size() <= MAX_REVISIONS && allowed.contains(revision)) {
            try {
                ProjectProfile profile = resolve(revision);
                if (matches(profile, projectId)) return profile;
            } catch (IOException | IllegalArgumentException ignored) {
                // Do not expose Git diagnostics, paths or manifest fragments.
            }
        }
        throw new BadRequestException("Profile unavailable or incompatible");
    }

    private boolean matches(ProjectProfile profile, UUID projectId) {
        UUID scope = profile.manifest().projectId();
        return scope == null || scope.equals(projectId);
    }

    private ProjectProfile resolve(String revision) throws IOException {
        if (!revision.matches("[0-9a-f]{40}")) throw new IllegalArgumentException();
        return new ProjectProfile(revision, ProfileManifest.parse(git.read(revision)));
    }
}
