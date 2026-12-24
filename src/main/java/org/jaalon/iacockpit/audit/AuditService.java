package org.jaalon.iacockpit.audit;

import org.jaalon.iacockpit.core.contract.ResourceId;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.persistence.EntityManager;
import jakarta.transaction.Transactional;
import org.jaalon.iacockpit.core.identity.ActorProvider;

@ApplicationScoped
public class AuditService {

    @Inject
    EntityManager entityManager;

    @Inject
    ActorProvider actorProvider;

    @Transactional(Transactional.TxType.MANDATORY)
    public void recordEvent(ResourceId resource, long revision, String operation) {
        entityManager.createNativeQuery("""
            insert into mutation_events (resource_kind, resource_id, revision, operation)
            values (?1, ?2, ?3, ?4)
            """).setParameter(1, resource.kind().name()).setParameter(2, resource.id())
            .setParameter(3, revision).setParameter(4, operation).executeUpdate();
    }

    @Transactional(Transactional.TxType.MANDATORY)
    public void log(String action, String resource, String details) {
        var actor = actorProvider.getCurrentActor();
        AuditLog log = new AuditLog(actor.id(), action, resource, details);
        entityManager.persist(log);
    }
}
