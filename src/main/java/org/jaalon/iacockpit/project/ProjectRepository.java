package org.jaalon.iacockpit.project;

import io.quarkus.hibernate.orm.panache.PanacheRepositoryBase;
import jakarta.enterprise.context.ApplicationScoped;
import java.util.List;
import java.util.UUID;

@ApplicationScoped
public class ProjectRepository implements PanacheRepositoryBase<Project, UUID> {
    public List<Project> findByOwnerId(String ownerId) {
        return list("ownerId", ownerId);
    }
}
