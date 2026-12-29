package org.jaalon.iacockpit.gateway.policy;

import org.jaalon.iacockpit.core.contract.ResourceId.Kind;
import org.jaalon.iacockpit.core.contract.Revision;
import org.jaalon.iacockpit.core.identity.Actor;

public final class GatewayPolicy {
    private GatewayPolicy() {}

    public static boolean permits(Actor actor, String localActorId, Access target, String operation) {
        if (actor == null || target == null || localActorId == null || localActorId.isBlank()
            || !localActorId.equals(actor.id())) return false;
        return switch (operation) {
            case "read" -> true;
            case "create" -> target instanceof Access.Collection;
            case "update" -> target instanceof Access.Item && target.kind() != Kind.MODEL_DRAFT;
            case "link", "unlink" -> target instanceof Access.Item
                && target.kind() == Kind.ACTION;
            case null, default -> false;
        };
    }

    public static boolean owns(Actor actor, String ownerId) {
        return actor != null && ownerId != null && ownerId.equals(actor.id());
    }

    public static boolean matches(Revision expected, Revision current) {
        return expected != null && expected.equals(current);
    }
}
