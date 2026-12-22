package org.jaalon.iacockpit.action;

import io.quarkus.hibernate.orm.panache.PanacheRepositoryBase;
import jakarta.enterprise.context.ApplicationScoped;
import java.util.List;
import java.util.UUID;

@ApplicationScoped
public class ActionProjectLinkRepository implements PanacheRepositoryBase<ActionProjectLink, ActionProjectLink.Id> {
    public List<ActionProjectLink> findByActionId(UUID actionId) {
        return list("id.actionId", actionId);
    }

    public void deleteByActionIdAndProjectId(UUID actionId, UUID projectId) {
        delete("id.actionId = ?1 and id.projectId = ?2", actionId, projectId);
    }
}
