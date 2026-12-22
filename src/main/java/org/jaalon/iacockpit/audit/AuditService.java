package org.jaalon.iacockpit.audit;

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
    public void log(String action, String resource, String details) {
        var actor = actorProvider.getCurrentActor();
        AuditLog log = new AuditLog(actor.id(), action, resource, details);
        entityManager.persist(log);
    }
}
