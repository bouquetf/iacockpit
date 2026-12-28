package org.jaalon.iacockpit;

import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.ws.rs.NotFoundException;
import jakarta.ws.rs.ServiceUnavailableException;
import org.eclipse.microprofile.config.inject.ConfigProperty;
import org.jaalon.iacockpit.TrackingSnapshot.TrackingPlan;
import org.jaalon.iacockpit.TrackingSnapshot.TrackingStory;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.NoSuchFileException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

@ApplicationScoped
public class TrackingReader {
    private static final String NUMBER = "[0-9]{3}";
    private static final String REVISION = "[a-f0-9]{40}";
    private static final Set<String> VERDICTS = Set.of("GO", "GO_WITH_RESERVATIONS", "NO_GO");
    private static final Set<String> MENTIONS = Set.of("Gradle", "Checkstyle", "JUnit", "Vitest",
        "Playwright", "Chromium", "axe", "lint", "OpenAPI", "Jenkins", "PostgreSQL", "Docker");
    private static final int LIMIT = 4 * 1024 * 1024;

    @Inject
    ObjectMapper mapper;

    @ConfigProperty(name = "tracking.directory")
    Optional<String> directory;

    @ConfigProperty(name = "tracking.preview-origin")
    Optional<String> origin;

    TrackingSnapshot read(UUID id) {
        Path file = Path.of(directory.orElseThrow(NotFoundException::new)).resolve(id + ".json");
        try (var input = Files.newInputStream(file, LinkOption.NOFOLLOW_LINKS)) {
            byte[] data = input.readNBytes(LIMIT + 1);
            require(data.length <= LIMIT);
            var snapshot = mapper.readValue(data, TrackingSnapshot.class);
            long now = System.currentTimeMillis();
            require(id.equals(snapshot.projectId()) && snapshot.baselineAt() > 0
                && snapshot.baselineAt() <= snapshot.collectedAt() && snapshot.collectedAt() <= now);
            validatePlans(snapshot.baseline());
            validatePlans(snapshot.stories().stream().map(TrackingStory::plan).toList());
            var stories = snapshot.stories().stream()
                .map(story -> filter(id, story, now, now - snapshot.collectedAt() >= 15000))
                .toList();
            return new TrackingSnapshot(id, snapshot.collectedAt(), snapshot.baselineAt(), snapshot.baseline(), stories);
        } catch (NoSuchFileException missing) {
            throw new NotFoundException();
        } catch (IOException | RuntimeException invalid) {
            // Parser errors may include source fragments or private filesystem paths.
            throw new ServiceUnavailableException();
        }
    }

    private static void validatePlans(List<TrackingPlan> plans) {
        Set<String> ids = new HashSet<>();
        for (var plan : plans) {
            require(plan.id().matches(NUMBER) && ids.add(plan.id()));
            require(plan.criteria().stream().allMatch(item -> item.matches("[a-f0-9]{64}")));
            require(plan.dependencies().stream().allMatch(item -> item.matches(NUMBER)));
            require(plan.milestones().stream().allMatch(item -> item.matches("Wave [0-9]+|V[0-9]+[.][0-9]+|[0-9]{4}-[0-9]{2}-[0-9]{2}")));
            if (plan.tasks() != null) {
                require(plan.tasks().stream().allMatch(item -> item.matches(NUMBER)));
                require(Set.copyOf(plan.tasks()).size() == plan.tasks().size());
            }
        }
    }

    private TrackingStory filter(UUID project, TrackingStory story, long now, boolean stale) {
        require(story.cycle() == null || story.cycle().matches(NUMBER));
        require(story.attempt() == null || story.attempt() > 0);
        require(story.revision() == null || story.revision().matches(REVISION));
        require(story.baseRevision() == null || story.baseRevision().matches(REVISION));
        require(story.integrationRevision() == null || (Boolean.TRUE.equals(story.integrated())
            && story.integrationRevision().matches(REVISION)));
        require(story.audit() == null || story.audit().matches("(?:[0-9]{4}-[0-9]{2}-[0-9]{2}|[0-9]{8})-[0-9]{4,6}-[a-f0-9]{7,40}"));
        require(story.verdict() == null || VERDICTS.contains(story.verdict()));
        require(story.cycleVerdict() == null || VERDICTS.contains(story.cycleVerdict()));
        require(story.verdict() == null || story.cycleVerdict() == null);
        // Older snapshots stored unbound cycle results in verdict.
        String cycleVerdict = story.revision() == null && story.verdict() != null ? story.verdict() : story.cycleVerdict();
        require(cycleVerdict == null || (story.cycle() != null && story.attempt() != null));
        boolean hideCycleEvidence = cycleVerdict != null && story.revision() != null;
        require(story.checks() == null || Set.of("PASSED", "FAILED", "PENDING").contains(story.checks()));
        var tasks = story.plan().tasks() == null ? List.<String>of() : story.plan().tasks();
        require(tasks.containsAll(story.completed()) && tasks.containsAll(story.receipts()));
        Set<String> names = new HashSet<>();
        for (var proof : story.evidence()) {
            require(proof.mentions() == null || MENTIONS.containsAll(proof.mentions()));
            require(names.add(proof.name()) && proof.digest().matches("[a-f0-9]{64}"));
            require(Set.of("plan", "result", "audit").contains(proof.name())
                || story.receipts().stream().anyMatch(task -> proof.name().equals("task-" + task)));
        }
        var expected = origin.filter(value -> value.matches("https://[a-zA-Z0-9.-]+(:[0-9]{1,5})?"))
            .map(value -> value + "/" + project + "/" + story.plan().id() + "/" + story.cycle()
                + "/" + story.attempt() + "/" + story.revision() + "/");
        boolean matches = "PASSED".equals(story.checks()) && story.cycle() != null && story.attempt() != null && story.revision() != null
            && expected.isPresent() && expected.get().equals(story.preview()) && story.expiresAt() != null;
        return new TrackingStory(story.plan(), story.cycle(), story.attempt(), story.revision(),
            story.completed().stream().distinct().toList(),
            hideCycleEvidence ? List.of() : story.receipts().stream().distinct().toList(),
            hideCycleEvidence ? null : story.audit(), story.revision() == null ? null : story.verdict(),
            story.checks(), story.integrated(),
            matches && !stale && story.expiresAt() > now ? story.preview() : null,
            matches ? story.expiresAt() : null, hideCycleEvidence ? List.of() : story.evidence(),
            story.baseRevision(), story.integrationRevision(), cycleVerdict);
    }

    private static void require(boolean valid) {
        if (!valid) throw new IllegalArgumentException();
    }
}
