package org.jaalon.iacockpit.project;

import io.quarkus.arc.Unremovable;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.persistence.EntityManager;
import jakarta.persistence.LockModeType;
import jakarta.transaction.Transactional;
import jakarta.ws.rs.BadRequestException;
import jakarta.ws.rs.NotFoundException;
import jakarta.ws.rs.WebApplicationException;
import jakarta.ws.rs.core.Response;
import java.io.IOException;
import java.util.List;
import java.util.UUID;
import org.jaalon.iacockpit.gateway.SecurityGateway;
import org.jaalon.iacockpit.project.InstructionEntry.Key;

@ApplicationScoped
@Unremovable
@Transactional
public class InstructionService {
    public record Document(String path, String text) {
        @Override
        public String toString() {
            return path;
        }
    }

    public record Journal(String revision, String step, String agent, String skill, List<String> reads) {
        public Journal {
            reads = List.copyOf(reads);
        }

        List<String> references() {
            String prefix = "skills/" + skill + "/references/";
            return reads.stream().filter(path -> path.startsWith(prefix))
                .map(path -> path.substring(prefix.length())).toList();
        }
    }

    public record Context(Journal journal, List<Document> documents) {
        public Context {
            documents = List.copyOf(documents);
        }
    }

    @Inject
    ProjectService projects;

    @Inject
    SecurityGateway gateway;

    @Inject
    EntityManager db;

    @Inject
    ProfileCatalog catalog;

    @Inject
    GitProfiles git;

    public Context prepare(UUID projectId, UUID attemptId, String step, List<String> references) {
        Key key = key(projectId, attemptId);
        gateway.item("project", projectId, "update");
        Project project = projects.getProject(projectId);
        if (step == null || references == null || references.size() > 16 || references.stream().anyMatch(java.util.Objects::isNull)) {
            throw new BadRequestException("Invalid instruction request");
        }
        List<String> requested = List.copyOf(references);
        // Serialize first preparations even when the journal row does not exist yet.
        db.lock(project, LockModeType.PESSIMISTIC_WRITE);
        var previous = db.find(InstructionEntry.class, key);
        if (previous != null) {
            if (!previous.journal.step().equals(step) || !previous.journal.references().equals(requested)) {
                throw new WebApplicationException("Instruction attempt already used", Response.Status.CONFLICT);
            }
            return replay(projectId, previous.journal);
        }
        if (project.profile == null) throw new BadRequestException("Project profile required");
        Context context = load(projectId, project.profile.revision(), step, requested);
        db.persist(new InstructionEntry(key, context.journal()));
        return context;
    }

    public Context resume(UUID projectId, UUID attemptId) {
        return replay(projectId, journal(projectId, attemptId));
    }

    public Journal journal(UUID projectId, UUID attemptId) {
        Key key = key(projectId, attemptId);
        projects.getProject(projectId);
        var entry = db.find(InstructionEntry.class, key);
        if (entry == null) throw new NotFoundException();
        return entry.journal;
    }

    private static Key key(UUID projectId, UUID attemptId) {
        if (projectId == null || attemptId == null) throw new BadRequestException("Invalid attempt");
        return new Key(projectId, attemptId);
    }

    private Context replay(UUID projectId, Journal journal) {
        Context result = load(projectId, journal.revision(), journal.step(), journal.references());
        if (!journal.equals(result.journal())) throw new BadRequestException("Instruction journal mismatch");
        return result;
    }

    private Context load(UUID projectId, String revision, String step, List<String> references) {
        var profile = catalog.require(revision, projectId);
        try {
            return new InstructionPackage(git, profile, step).load(references);
        } catch (IOException | RuntimeException invalid) {
            throw new BadRequestException("Instructions unavailable or incompatible");
        }
    }
}
