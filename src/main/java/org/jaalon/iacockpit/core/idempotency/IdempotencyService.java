package org.jaalon.iacockpit.core.idempotency;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.persistence.EntityManager;
import jakarta.transaction.Transactional;
import jakarta.ws.rs.NotFoundException;
import jakarta.ws.rs.WebApplicationException;
import jakarta.ws.rs.core.UriBuilder;
import org.jaalon.iacockpit.core.idempotency.IdempotentResult.Headers;
import org.jaalon.iacockpit.core.identity.ActorProvider;

import java.net.URI;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.Optional;
import java.util.UUID;
import java.util.function.Consumer;

@ApplicationScoped
@Transactional(Transactional.TxType.MANDATORY)
public class IdempotencyService {

    @Inject
    ActorProvider actorProvider;

    @Inject
    EntityManager entityManager;

    @Inject
    ObjectMapper objectMapper;

    public record Command(String key, String method, String path, Object request) {}

    public Optional<IdempotentResult> replay(Command command) {
        return replay(command, null, body -> {});
    }

    public Optional<IdempotentResult> replay(Command command, URI collection, Consumer<JsonNode> authorize) {
        // Serialize even the first two requests for an absent key, across application instances.
        entityManager.createNativeQuery("select 1 from pg_advisory_xact_lock(hashtextextended(?1, 0))")
            .setParameter(1, command.key()).getSingleResult();
        var stored = entityManager.find(IdempotencyKey.class, command.key());
        if (stored == null) return Optional.empty();
        if (!actorProvider.getCurrentActor().id().equals(stored.actorId)) throw new NotFoundException();
        if (!stored.method.equals(command.method()) || !stored.path.equals(command.path())) throw conflict();

        try {
            var body = stored.responseBody == null ? null : objectMapper.readTree(stored.responseBody);
            String id = collection == null ? null : creationId(body);
            if (body != null) authorize.accept(body);
            if (stored.responseHeaders == null) {
                // Older rows contain a Java record hash and no HTTP headers.
                String legacy = command.request() == null ? null : String.valueOf(command.request().toString().hashCode());
                if (!java.util.Objects.equals(legacy, stored.requestHash)) throw conflict();
                Long revision = body == null ? null : body.path("revision").longValue();
                URI location = collection == null ? null : UriBuilder.fromUri(collection).path(id).build();
                return Optional.of(new IdempotentResult(stored.responseStatus, stored.responseBody, new Headers(revision, location)));
            }
            if (!fingerprint(command.request()).equals(stored.requestHash)) throw conflict();
            var headers = objectMapper.readValue(stored.responseHeaders, Headers.class);
            return Optional.of(new IdempotentResult(stored.responseStatus, stored.responseBody, headers));
        } catch (JsonProcessingException e) {
            throw new IllegalStateException("Invalid stored response", e);
        }
    }

    private String creationId(JsonNode body) {
        if (body == null || !body.path("id").isTextual()) throw conflict();
        String id = body.path("id").asText();
        try {
            if (!UUID.fromString(id).toString().equalsIgnoreCase(id)) throw conflict();
            return id;
        } catch (IllegalArgumentException invalidId) {
            throw conflict();
        }
    }

    public IdempotentResult save(Command command, int status, Object dto, Long revision, URI location) {
        try {
            var headers = new Headers(revision, location);
            String body = dto == null ? null : objectMapper.writeValueAsString(dto);
            var stored = new IdempotencyKey(command.key(), command.method(), command.path(),
                fingerprint(command.request()), status, body, objectMapper.writeValueAsString(headers));
            stored.actorId = actorProvider.getCurrentActor().id();
            entityManager.persist(stored);
            return new IdempotentResult(status, body, headers);
        } catch (JsonProcessingException e) {
            throw new IllegalStateException("Cannot serialize response", e);
        }
    }

    private String fingerprint(Object request) throws JsonProcessingException {
        try {
            byte[] json = objectMapper.writeValueAsBytes(request);
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(json));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    private WebApplicationException conflict() {
        return new WebApplicationException("Idempotency-Key conflict", 409);
    }
}
