package org.jaalon.iacockpit.modeling;

import com.fasterxml.jackson.annotation.JsonInclude;
import org.eclipse.microprofile.openapi.annotations.media.Schema;

import java.util.List;
import java.util.UUID;

@Schema(requiredProperties = {"id", "projectId", "revision", "name", "types"})
public record ModelDraft(UUID id, UUID projectId, long revision, String name, List<DraftType> types) {
    @Schema(requiredProperties = {"id", "name", "properties"})
    public record DraftType(UUID id, String name, List<DraftProperty> properties) {}

    @Schema(requiredProperties = {"id", "name", "kind", "required"})
    public record DraftProperty(UUID id, String name, PropertyKind kind, boolean required,
                                @JsonInclude(JsonInclude.Include.NON_NULL) List<String> options) {}

    static ModelDraft create(UUID projectId, ModelDraftRequest request) {
        var types = request.types().stream().map(type -> {
            var properties = type.properties().stream().map(property -> new DraftProperty(
                UUID.randomUUID(), property.name().strip(), property.kind(), property.required(),
                property.options() == null ? null : property.options().stream().map(String::strip).toList()
            )).toList();
            return new DraftType(UUID.randomUUID(), type.name().strip(), properties);
        }).toList();
        return new ModelDraft(UUID.randomUUID(), projectId, 0, request.name().strip(), types);
    }
}
