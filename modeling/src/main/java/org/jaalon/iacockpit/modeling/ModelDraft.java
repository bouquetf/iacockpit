package org.jaalon.iacockpit.modeling;

import com.fasterxml.jackson.annotation.JsonInclude;
import org.eclipse.microprofile.openapi.annotations.media.Schema;

import java.util.List;
import java.util.TreeMap;
import java.util.UUID;

@Schema(requiredProperties = {"id", "projectId", "revision", "name", "types"})
public record ModelDraft(UUID id, UUID projectId, long revision, String name, List<DraftType> types,
                         @JsonInclude(JsonInclude.Include.NON_NULL) List<DraftRelation> relations) {
    @Schema(requiredProperties = {"id", "name", "properties"})
    public record DraftType(UUID id, String name, List<DraftProperty> properties) {}

    @Schema(requiredProperties = {"id", "name", "kind", "required"})
    public record DraftProperty(UUID id, String name, PropertyKind kind, boolean required,
                                @JsonInclude(JsonInclude.Include.NON_NULL) List<String> options) {}

    @Schema(requiredProperties = {"id", "name", "sourceTypeId", "targetTypeId", "min"})
    public record DraftRelation(UUID id, String name, UUID sourceTypeId, UUID targetTypeId,
                                @Schema(minimum = "0", maximum = "2147483647") int min,
                                @Schema(minimum = "0", maximum = "2147483647")
                                @JsonInclude(JsonInclude.Include.NON_NULL) Integer max,
                                @JsonInclude(JsonInclude.Include.NON_NULL) List<RelationExample> examples) {}

    static ModelDraft create(UUID projectId, ModelDraftRequest request) {
        var types = request.types().stream().map(type -> {
            var properties = type.properties().stream().map(property -> new DraftProperty(
                UUID.randomUUID(), property.name().strip(), property.kind(), property.required(),
                property.options() == null ? null : property.options().stream().map(String::strip).toList()
            )).toList();
            return new DraftType(UUID.randomUUID(), type.name().strip(), properties);
        }).toList();
        return new ModelDraft(UUID.randomUUID(), projectId, 0, request.name().strip(), types,
            resolve(types, request.relations()));
    }

    private static List<DraftRelation> resolve(List<DraftType> types, List<ModelDraftRequest.RelationDefinition> relations) {
        if (relations == null) return null;
        var ids = new TreeMap<String, UUID>(String.CASE_INSENSITIVE_ORDER);
        types.forEach(type -> ids.put(type.name(), type.id()));
        return relations.stream().map(relation -> new DraftRelation(
            UUID.randomUUID(), relation.name().strip(),
            ids.get(relation.source().strip()), ids.get(relation.target().strip()),
            relation.min(), relation.max(),
            relation.examples() == null ? null : relation.examples().stream().map(RelationExample::trimmed).toList()
        )).toList();
    }
}
