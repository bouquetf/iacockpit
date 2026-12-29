package org.jaalon.iacockpit.gateway.policy;

import org.jaalon.iacockpit.core.contract.ResourceId;
import org.jaalon.iacockpit.core.contract.ResourceId.Kind;

import java.util.Optional;
import java.util.UUID;

/** An alias is discarded before authorization so it cannot change the decision. */
public sealed interface Access {
    Kind kind();

    record Collection(Kind kind) implements Access {
        public Collection {
            java.util.Objects.requireNonNull(kind);
        }
    }

    record Item(ResourceId resource) implements Access {
        public Item {
            java.util.Objects.requireNonNull(resource);
        }

        @Override
        public Kind kind() {
            return resource.kind();
        }
    }

    static Optional<Access> collection(String alias, String operation) {
        return switch (alias) {
            case "projects" -> "read".equals(operation) || "create".equals(operation)
                ? Optional.of(new Collection(Kind.PROJECT)) : Optional.empty();
            case "model-drafts" -> "create".equals(operation)
                ? Optional.of(new Collection(Kind.MODEL_DRAFT)) : Optional.empty();
            case "actions" -> "create".equals(operation) ? Optional.of(new Collection(Kind.ACTION)) : Optional.empty();
            case "project-actions" -> "read".equals(operation) ? Optional.of(new Collection(Kind.ACTION)) : Optional.empty();
            case null, default -> Optional.empty();
        };
    }

    static Optional<Access> item(String alias, UUID id, String operation) {
        if (id == null) return Optional.empty();
        Kind kind = switch (alias) {
            case "project" -> "read".equals(operation) || "update".equals(operation) ? Kind.PROJECT : null;
            case "project-reference" -> "read".equals(operation) ? Kind.PROJECT : null;
            case "model-draft" -> "read".equals(operation) ? Kind.MODEL_DRAFT : null;
            case "action" -> "read".equals(operation) || "update".equals(operation) ? Kind.ACTION : null;
            case "project-action" -> "read".equals(operation) ? Kind.ACTION : null;
            case "project-links" -> "link".equals(operation) || "unlink".equals(operation) ? Kind.ACTION : null;
            case null, default -> null;
        };
        return kind == null ? Optional.empty() : Optional.of(new Item(new ResourceId(kind, id)));
    }
}
