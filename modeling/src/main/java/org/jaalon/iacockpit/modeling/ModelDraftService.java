package org.jaalon.iacockpit.modeling;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.persistence.EntityManager;
import jakarta.transaction.Transactional;
import jakarta.ws.rs.BadRequestException;
import jakarta.ws.rs.NotFoundException;
import jakarta.ws.rs.core.Response;
import jakarta.ws.rs.core.UriBuilder;
import org.jaalon.iacockpit.audit.AuditService;
import org.jaalon.iacockpit.core.contract.ProjectReferences;
import org.jaalon.iacockpit.core.contract.ResourceId;
import org.jaalon.iacockpit.core.exception.InputProblem;
import org.jaalon.iacockpit.core.idempotency.IdempotencyKeys;
import org.jaalon.iacockpit.core.idempotency.IdempotencyService;
import org.jaalon.iacockpit.core.idempotency.IdempotentResult;
import org.jaalon.iacockpit.gateway.SecurityGateway;

import java.net.URI;
import java.util.UUID;

@ApplicationScoped
@Transactional
public class ModelDraftService {
    @Inject
    SecurityGateway gateway;

    @Inject
    ProjectReferences projects;

    @Inject
    IdempotencyService idempotency;

    @Inject
    AuditService audit;

    @Inject
    EntityManager db;

    @Inject
    ObjectMapper mapper;

    public ModelDraft get(UUID projectId, UUID draftId) {
        gateway.item("model-draft", draftId, "read");
        projects.requireAccessible(projectId);
        return db.createQuery("""
            select draft from ModelDraftEntity draft
            where draft.projectId = :project and draft.id = :id
            """, ModelDraftEntity.class)
            .setParameter("project", projectId).setParameter("id", draftId)
            .getResultStream().findFirst().orElseThrow(NotFoundException::new).document;
    }

    public IdempotentResult create(UUID projectId, JsonNode body, String key, String path, URI collection) {
        gateway.collection("model-drafts", "create");
        projects.requireAccessible(projectId);
        IdempotencyKeys.validate(key);
        var errors = ModelDraftValidation.errors(body);
        if (!errors.isEmpty()) {
            throw new BadRequestException(Response.status(400).entity(InputProblem.invalidFields(errors))
                .type("application/problem+json").build());
        }

        var request = mapper.convertValue(body, ModelDraftRequest.class);
        var command = new IdempotencyService.Command(key, "POST", path, request);
        var replay = idempotency.replay(command, collection, stored ->
            get(projectId, UUID.fromString(stored.get("id").asText())));
        if (replay.isPresent()) return replay.get();

        var draft = ModelDraft.create(projectId, request);
        db.persist(new ModelDraftEntity(draft));
        audit.log("CREATE", "model-draft/" + draft.id(), "Created model draft in project " + projectId);
        audit.recordEvent(new ResourceId(ResourceId.Kind.MODEL_DRAFT, draft.id()), draft.revision(), "CREATE");
        return idempotency.save(command, 201, draft, draft.revision(),
            UriBuilder.fromUri(collection).path(draft.id().toString()).build());
    }
}
