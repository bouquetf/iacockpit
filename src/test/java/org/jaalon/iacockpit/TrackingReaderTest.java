package org.jaalon.iacockpit;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import jakarta.ws.rs.ForbiddenException;
import jakarta.ws.rs.NotFoundException;
import jakarta.ws.rs.ServiceUnavailableException;
import org.jaalon.iacockpit.TrackingSnapshot.TrackingPlan;
import org.jaalon.iacockpit.TrackingSnapshot.TrackingStory;
import org.jaalon.iacockpit.project.ProjectService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

class TrackingReaderTest {
    @TempDir
    Path root;

    private final UUID project = UUID.randomUUID();
    private final TrackingReader reader = new TrackingReader();
    private final TrackingPlan plan = new TrackingPlan("062", List.of("a".repeat(64)),
        List.of("032"), List.of("Wave 2", "V0.2"), List.of("001"), false);
    private final String origin = "https://preview.example.org";
    private final String revision = "a".repeat(40);
    private final String url = origin + "/" + project + "/062/001/1/" + revision + "/";
    private final long now = System.currentTimeMillis();

    @BeforeEach
    void configure() {
        reader.mapper = new ObjectMapper();
        reader.directory = Optional.of(root.toString());
        reader.origin = Optional.of(origin);
    }

    private void save(int attempt, String sha, String preview, long expiry, long collected) throws IOException {
        var story = new TrackingStory(plan, "001", attempt, sha, List.of("001", "001"),
            List.of("001"), null, "GO", "PASSED", false, preview, expiry, List.of(), "c".repeat(40), null, null);
        var snapshot = new TrackingSnapshot(project, collected, now - 60000, List.of(plan), List.of(story));
        reader.mapper.writeValue(root.resolve(project + ".json").toFile(), snapshot);
    }

    private TrackingStory latest() {
        return reader.read(project).stories().getFirst();
    }

    @Test
    void separatesCycleAndCandidateVerdictsAcrossSnapshotVersions() throws IOException {
        save(1, null, null, now + 60000, now);
        var path = root.resolve(project + ".json");
        var snapshot = reader.mapper.readTree(path.toFile());
        var story = (ObjectNode) snapshot.at("/stories/0");
        story.remove("cycleVerdict");
        story.put("audit", "2026-12-27-1321-7fba426");
        story.putArray("evidence").addObject().put("name", "result").put("digest", "b".repeat(64));
        reader.mapper.writeValue(path.toFile(), snapshot);
        var legacy = latest();
        assertNull(legacy.verdict());
        assertEquals("GO", legacy.cycleVerdict());
        assertEquals("result", legacy.evidence().getFirst().name());

        story.remove("verdict");
        story.put("cycleVerdict", "GO_WITH_RESERVATIONS");
        reader.mapper.writeValue(path.toFile(), snapshot);
        var cycle = latest();
        assertEquals("GO_WITH_RESERVATIONS", cycle.cycleVerdict());
        assertNull(cycle.verdict());
        assertEquals("2026-12-27-1321-7fba426", cycle.audit());
        assertEquals(List.of("001"), cycle.receipts());
        assertEquals(1, cycle.evidence().size());

        story.put("revision", revision).put("preview", url);
        reader.mapper.writeValue(path.toFile(), snapshot);
        var candidate = latest();
        assertEquals("GO_WITH_RESERVATIONS", candidate.cycleVerdict());
        assertNull(candidate.verdict());
        assertNull(candidate.audit());
        assertTrue(candidate.receipts().isEmpty());
        assertTrue(candidate.evidence().isEmpty());
        assertEquals("PASSED", candidate.checks());
        assertEquals(url, candidate.preview());

        story.remove("cycleVerdict");
        story.put("verdict", "GO");
        reader.mapper.writeValue(path.toFile(), snapshot);
        assertNull(latest().cycleVerdict());
        assertEquals("GO", latest().verdict());
        assertEquals(1, latest().evidence().size());
    }

    @Test
    void rejectsUnknownOrAmbiguousVerdicts() throws IOException {
        save(1, revision, url, now + 60000, now);
        var path = root.resolve(project + ".json");
        var snapshot = reader.mapper.readTree(path.toFile());
        var story = (ObjectNode) snapshot.at("/stories/0");
        story.put("cycleVerdict", "GO");
        reader.mapper.writeValue(path.toFile(), snapshot);
        assertThrows(ServiceUnavailableException.class, this::latest);
        story.remove("verdict");
        story.put("cycleVerdict", "secret");
        reader.mapper.writeValue(path.toFile(), snapshot);
        assertNull(assertThrows(ServiceUnavailableException.class, this::latest).getCause());
        story.put("cycleVerdict", "NO_GO").remove("attempt");
        reader.mapper.writeValue(path.toFile(), snapshot);
        assertThrows(ServiceUnavailableException.class, this::latest);
    }

    @Test
    void neverReusesAnEarlierPreviewOrExposesCredentials() throws IOException {
        save(1, revision, url, now + 60000, now);
        assertEquals(url, latest().preview());
        assertEquals(List.of("001"), latest().completed());
        assertFalse(latest().integrated());
        save(2, revision, url, now + 60000, now);
        assertNull(latest().preview());
        save(2, "b".repeat(40), url, now + 60000, now);
        assertNull(latest().preview());
        save(1, revision, url, now - 1, now);
        assertNull(latest().preview());
        assertEquals(now - 1, latest().expiresAt());
        save(1, revision, url, now + 60000, now - 15000);
        assertNull(latest().preview());
        for (String invalid : List.of(url + "?token=secret", url.replace("preview", "evil"),
                url.replace(project.toString(), UUID.randomUUID().toString()), url.replace("062", "063"))) {
            save(1, revision, invalid, now + 60000, now);
            assertNull(latest().preview());
            assertNull(latest().expiresAt());
        }
    }

    @Test
    void deniesOtherScopesAndHidesParsingFailures() throws IOException {
        var other = UUID.randomUUID();
        assertThrows(NotFoundException.class, () -> reader.read(other));
        save(1, revision, url, now + 60000, now);
        Files.copy(root.resolve(project + ".json"), root.resolve(other + ".json"));
        assertThrows(ServiceUnavailableException.class, () -> reader.read(other));
        save(1, "secret", url, now + 60000, now);
        assertNull(assertThrows(ServiceUnavailableException.class, this::latest).getCause());
    }

    @Test
    void acceptsOnlyKnownEvidenceTermsAndRevisionFormats() throws IOException {
        save(1, revision, url, now + 60000, now);
        var path = root.resolve(project + ".json");
        var valid = Files.readString(path).replace("\"evidence\":[]",
            "\"evidence\":[{\"name\":\"task-001\",\"digest\":\"" + "a".repeat(64) + "\",\"mentions\":[\"Gradle\"]}]");
        Files.writeString(path, valid);
        assertEquals("c".repeat(40), latest().baseRevision());
        assertEquals(List.of("Gradle"), latest().evidence().getFirst().mentions());
        Files.writeString(path, valid.replace("Gradle", "../secret"));
        assertThrows(ServiceUnavailableException.class, this::latest);
        Files.writeString(path, valid.replace("c".repeat(40), "../secret"));
        assertThrows(ServiceUnavailableException.class, this::latest);
    }

    @Test
    void checksProjectAccessBeforeEveryRead() throws IOException {
        var route = new ProjectTrackingResource();
        route.projects = mock(ProjectService.class);
        route.tracking = reader;
        save(1, revision, url, now + 60000, now);
        when(route.projects.getProject(project)).thenReturn(null).thenThrow(new ForbiddenException());
        try (var response = route.read(project)) {
            assertEquals("no-store", response.getHeaderString("Cache-Control"));
            assertEquals(project, ((TrackingSnapshot) response.getEntity()).projectId());
        }
        assertThrows(ForbiddenException.class, () -> route.read(project));
        verify(route.projects, times(2)).getProject(project);
        verifyNoMoreInteractions(route.projects);
    }
}
