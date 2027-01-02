package org.jaalon.iacockpit.project;

import io.quarkus.narayana.jta.QuarkusTransaction;
import io.quarkus.test.InjectMock;
import io.quarkus.test.junit.QuarkusMock;
import io.quarkus.test.junit.QuarkusTest;
import jakarta.inject.Inject;
import jakarta.persistence.EntityManager;
import jakarta.ws.rs.BadRequestException;
import jakarta.ws.rs.NotFoundException;
import jakarta.ws.rs.WebApplicationException;
import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.Callable;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import org.jaalon.iacockpit.core.exception.UnauthorizedException;
import org.jaalon.iacockpit.core.identity.Actor;
import org.jaalon.iacockpit.core.identity.ActorProvider;
import org.jaalon.iacockpit.project.InstructionService.Context;
import org.jaalon.iacockpit.project.InstructionService.Document;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.when;

@QuarkusTest
public class InstructionJourneyTest {
    private static final List<String> REQUEST = List.of("end.md", "start.md");
    private final UUID project = UUID.randomUUID();
    private final UUID other = UUID.randomUUID();
    private final UUID attempt = UUID.randomUUID();

    @Inject
    InstructionService service;

    @Inject
    EntityManager db;

    @Inject
    GitProfiles git;

    @Inject
    ProfileCatalog catalog;

    @InjectMock
    ActorProvider actors;

    private ProfileCatalog configure(InstructionRepository repository) {
        var approved = new ProfileCatalog();
        approved.git = repository;
        approved.revisions = Optional.of(List.of(repository.first, repository.second, repository.legacy));
        QuarkusMock.installMockForInstance(repository, git);
        QuarkusMock.installMockForInstance(approved, catalog);
        when(actors.getCurrentActor()).thenReturn(new Actor("local-admin", "Fixture"));
        QuarkusTransaction.requiringNew().run(() -> {
            db.persist(new Project(project, "iac036", null, "local-admin"));
            db.persist(new Project(other, "iac036-other", null, "local-admin"));
        });
        return approved;
    }

    @Test
    void enforcesTheReferenceLimitBeforeGitAndReplaysAllSixteenReferences(@TempDir Path temporary) throws Exception {
        var repository = new InstructionRepository(temporary);
        var declared = InstructionRepository.references(16);
        String revision = repository.revisionWithReferences(declared);
        var approved = configure(repository);
        approved.revisions = Optional.of(List.of(revision, repository.second));
        select(project, revision);
        repository.reads.clear();

        var oversized = InstructionRepository.references(17);
        var failure = assertThrows(BadRequestException.class,
            () -> service.prepare(project, attempt, "proposal", oversized));
        assertEquals("Invalid instruction request", failure.getMessage());
        assertTrue(repository.reads.isEmpty());
        assertThrows(NotFoundException.class, () -> service.journal(project, attempt));
        assertEquals(0L, count(project));

        var request = declared.reversed();
        var documents = new ArrayList<>(List.of(
            new Document("skills/modeling/rules/required.md", "Rule C"),
            new Document("skills/modeling/prompts/brief.md", "Prompt C"),
            new Document("skills/modeling/SKILL.md", "---\nname: modeling\ndescription: Example\n---\nprivate-marker-C")));
        for (String path : request) {
            documents.add(new Document("skills/modeling/references/" + path, "Content of " + path));
        }
        var paths = new ArrayList<>(List.of("profile.yaml", "skills/modeling/instructions.yaml"));
        documents.forEach(document -> paths.add(document.path()));
        var expectedReads = paths.stream().map(path -> revision + ":" + path).toList();
        var journal = new InstructionService.Journal(revision, "proposal", "model-designer", "modeling", paths);
        var expected = new Context(journal, documents);
        assertEquals(expected, service.prepare(project, attempt, "proposal", request));
        assertEquals(expectedReads, repository.reads);
        assertEquals(journal, service.journal(project, attempt));
        assertEquals(1L, count(project));

        select(project, repository.second);
        repository.reads.clear();
        assertEquals(expected, service.resume(project, attempt));
        assertEquals(expectedReads, repository.reads);
        assertEquals(journal, service.journal(project, attempt));
        assertEquals(1L, count(project));
    }

    @Test
    void pinsTheOriginalPackageAcrossTransactionsAndRepositoryChanges(@TempDir Path temporary) throws Exception {
        var repository = new InstructionRepository(temporary);
        var approved = configure(repository);

        assertThrows(BadRequestException.class, () -> service.prepare(project, attempt, "proposal", REQUEST));
        select(project, repository.legacy);
        assertThrows(BadRequestException.class, () -> service.prepare(project, attempt, "proposal", REQUEST));
        select(project, repository.first);
        select(other, repository.first);
        rejectIncompletePreparations();

        repository.reads.clear();
        assertEquals(repository.first, repository.head());
        repository.advanceDuringRead = true;
        var initial = service.prepare(project, attempt, "proposal", REQUEST);
        assertEquals(repository.second, repository.head());
        assertEquals(List.of("Rule A", "Prompt A", "---\nname: modeling\ndescription: Example\n---\nprivate-marker-A",
            "End A", "Start A"), initial.documents().stream().map(InstructionService.Document::text).toList());
        assertEquals(List.of("profile.yaml", "skills/modeling/instructions.yaml", "skills/modeling/rules/required.md",
            "skills/modeling/prompts/brief.md", "skills/modeling/SKILL.md", "skills/modeling/references/end.md",
            "skills/modeling/references/start.md"), initial.journal().reads());
        assertEquals(initial.journal().reads().stream().map(path -> repository.first + ":" + path).toList(),
            repository.reads);
        assertEquals(repository.first, initial.journal().revision());
        assertEquals("model-designer", initial.journal().agent());
        assertThrows(NotFoundException.class, () -> service.journal(other, attempt));
        repository.reads.clear();
        var verification = service.prepare(other, attempt, "verification", List.of());
        assertEquals("model-reviewer", verification.journal().agent());
        assertEquals("verification", verification.journal().skill());
        assertEquals(3, verification.documents().size());
        assertEquals(List.of("profile.yaml", "skills/verification/instructions.yaml", "skills/verification/rules/required.md",
            "skills/verification/prompts/brief.md", "skills/verification/SKILL.md").stream()
            .map(path -> repository.first + ":" + path).toList(), repository.reads);

        select(project, repository.second);
        assertEquals(initial, service.resume(project, attempt));
        assertEquals(initial, service.prepare(project, attempt, "proposal", REQUEST));
        assertEquals(initial, service.resume(project, attempt));
        assertEquals(1L, count(project));
        assertEquals(1L, count(other));
        repository.reads.clear();
        assertEquals(409, assertThrows(WebApplicationException.class,
            () -> service.prepare(project, attempt, "proposal", REQUEST.reversed())).getResponse().getStatus());
        assertEquals(409, assertThrows(WebApplicationException.class,
            () -> service.prepare(project, attempt, "verification", REQUEST)).getResponse().getStatus());
        assertTrue(repository.reads.isEmpty());

        prepareConcurrently(repository.second);
        rejectConcurrentPermutation(repository.second);
        QuarkusTransaction.requiringNew().run(() -> db.find(Project.class, other).ownerId = "other");
        repository.reads.clear();
        assertThrows(NotFoundException.class, () -> service.journal(other, attempt));
        assertThrows(NotFoundException.class, () -> service.resume(other, attempt));
        assertThrows(NotFoundException.class, () -> service.prepare(other, attempt, "verification", List.of()));
        assertTrue(repository.reads.isEmpty());

        approved.revisions = Optional.of(List.of(repository.second));
        assertThrows(BadRequestException.class, () -> service.resume(project, attempt));
        assertEquals(initial.journal(), service.journal(project, attempt));
        assertTrue(repository.reads.isEmpty());

        approved.revisions = Optional.of(List.of(repository.first, repository.second));
        verifyRepositoryRecovery(repository, initial);

        when(actors.getCurrentActor()).thenReturn(new Actor("other", "Other"));
        assertThrows(UnauthorizedException.class, () -> service.journal(project, attempt));
        assertThrows(UnauthorizedException.class, () -> service.resume(project, attempt));
        assertThrows(UnauthorizedException.class, () -> service.prepare(project, attempt, "proposal", REQUEST));
        assertEquals(3L, count(project));
    }

    private void verifyRepositoryRecovery(InstructionRepository repository, Context initial) throws IOException {
        Optional<Path> directory = repository.repository;
        long before = count(project);
        repository.reads.clear();
        try {
            repository.repository = Optional.empty();
            var failure = assertThrows(BadRequestException.class, () -> service.resume(project, attempt));
            assertEquals("Profile unavailable or incompatible", failure.getMessage());
            assertFalse(failure.toString().contains("private-marker"));
            assertNull(failure.getCause());
            assertTrue(repository.reads.isEmpty());
            assertEquals(initial.journal(), service.journal(project, attempt));
            assertEquals(before, count(project));
        } finally {
            repository.repository = directory;
        }

        repository.reads.clear();
        assertEquals(initial, service.resume(project, attempt));
        assertEquals(initial.journal().reads().stream().map(path -> repository.first + ":" + path).toList(),
            repository.reads);
        assertEquals(repository.second, repository.head());
        assertEquals(initial.journal(), service.journal(project, attempt));
        assertEquals(before, count(project));
    }

    private void select(UUID id, String revision) {
        QuarkusTransaction.requiringNew().run(() -> db.find(Project.class, id).profile = catalog.require(revision, id));
    }

    private void rejectIncompletePreparations() {
        for (String invalid : List.of("link.md", "missing.md", "unknown.md", "../other.md")) {
            var failure = assertThrows(BadRequestException.class,
                () -> service.prepare(project, attempt, "proposal", List.of("start.md", invalid)));
            assertFalse(failure.toString().contains("private-marker"));
            assertNull(failure.getCause());
            assertThrows(NotFoundException.class, () -> service.journal(project, attempt));
        }
        assertEquals(0L, count(project));
    }

    private Callable<Context> preparation(CyclicBarrier barrier, UUID next, List<String> references) {
        return () -> {
            barrier.await(10, TimeUnit.SECONDS);
            return service.prepare(project, next, "proposal", references);
        };
    }

    private void prepareConcurrently(String revision) throws Exception {
        var call = preparation(new CyclicBarrier(2), UUID.randomUUID(), REQUEST);
        try (var pool = Executors.newFixedThreadPool(2)) {
            var left = pool.submit(call);
            var right = pool.submit(call);
            var result = left.get(30, TimeUnit.SECONDS);
            assertEquals(result, right.get(30, TimeUnit.SECONDS));
            assertEquals(revision, result.journal().revision());
            assertEquals("End B", result.documents().get(3).text());
        }
        assertEquals(2L, count(project));
    }

    private void rejectConcurrentPermutation(String revision) throws Exception {
        long before = count(project);
        UUID next = UUID.randomUUID();
        var barrier = new CyclicBarrier(2);
        Context winner;
        try (var pool = Executors.newFixedThreadPool(2)) {
            var forward = pool.submit(preparation(barrier, next, REQUEST));
            var reverse = pool.submit(preparation(barrier, next, REQUEST.reversed()));
            var first = resultOrConflict(forward);
            var second = resultOrConflict(reverse);
            assertNotEquals(first.isPresent(), second.isPresent(), "Expected one success and one conflict");
            winner = first.orElseGet(second::orElseThrow);
            assertEquals(revision, winner.journal().revision());
            assertEquals(first.isPresent() ? REQUEST : REQUEST.reversed(), winner.journal().references());
            var documents = List.of(new Document("skills/modeling/references/end.md", "End B"),
                new Document("skills/modeling/references/start.md", "Start B"));
            assertEquals(first.isPresent() ? documents : documents.reversed(),
                winner.documents().stream().skip(3).toList());
        }
        assertEquals(before + 1, count(project));
        assertEquals(winner.journal(), service.journal(project, next));
        assertEquals(winner, service.resume(project, next));
        assertEquals(before + 1, count(project));
    }

    private static Optional<Context> resultOrConflict(Future<Context> result) throws Exception {
        try {
            return Optional.of(result.get(30, TimeUnit.SECONDS));
        } catch (ExecutionException failure) {
            var conflict = assertInstanceOf(WebApplicationException.class, failure.getCause());
            assertEquals(409, conflict.getResponse().getStatus());
            assertFalse(conflict.toString().contains("private-marker"));
            return Optional.empty();
        }
    }

    private long count(UUID id) {
        return QuarkusTransaction.requiringNew().call(() -> {
            List<?> entries = db.createNativeQuery("select cast(journal as text) from instruction_journal where project_id = ?1")
                .setParameter(1, id).getResultList();
            assertFalse(entries.toString().contains("private-marker"));
            return (long) entries.size();
        });
    }

    @AfterEach
    void removeFixtures() {
        QuarkusTransaction.requiringNew().run(() -> {
            db.createNativeQuery("delete from instruction_journal where project_id in (?1, ?2)")
                .setParameter(1, project).setParameter(2, other).executeUpdate();
            db.createNativeQuery("delete from projects where id in (?1, ?2)")
                .setParameter(1, project).setParameter(2, other).executeUpdate();
        });
    }
}
