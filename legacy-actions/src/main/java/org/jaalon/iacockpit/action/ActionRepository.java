package org.jaalon.iacockpit.action;

import io.quarkus.hibernate.orm.panache.PanacheRepositoryBase;
import jakarta.enterprise.context.ApplicationScoped;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

@ApplicationScoped
public class ActionRepository implements PanacheRepositoryBase<Action, UUID> {
    public Optional<Action> findWithPlanning(UUID id) {
        // Read both parts of the revision from the same PostgreSQL statement snapshot.
        return find("from Action a left join fetch a.planning where a.id = ?1", id).firstResultOptional();
    }

    public long currentRevision(UUID id) {
        return getEntityManager().createQuery("select a.revision from Action a where a.id = :id", Long.class)
            .setParameter("id", id).getSingleResult();
    }

    public List<Action> findForProject(UUID projectId, String ownerId, boolean includeLinked) {
        String query = """
            from Action a left join fetch a.planning
            where a.ownerId = ?2 and
            """;
        String scope = includeLinked ? """
            (a.primaryProjectId = ?1 or exists (
                select 1 from ActionProjectLink link
                where link.id.projectId = ?1 and link.id.actionId = a.id
            ))
            order by case when a.primaryProjectId = ?1 then 0 else 1 end
            """ : "a.primaryProjectId = ?1";
        return list(query + scope, projectId, ownerId);
    }
}
