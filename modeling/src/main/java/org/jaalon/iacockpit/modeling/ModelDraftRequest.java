package org.jaalon.iacockpit.modeling;

import com.fasterxml.jackson.annotation.JsonInclude;
import org.eclipse.microprofile.openapi.annotations.media.Schema;

import java.util.List;

@Schema(requiredProperties = {"name", "types"})
public record ModelDraftRequest(String name, @Schema(minItems = 1) List<TypeDefinition> types,
    @JsonInclude(JsonInclude.Include.NON_NULL) List<RelationDefinition> relations) {
    @Schema(requiredProperties = {"name", "properties"})
    public record TypeDefinition(String name, @Schema(minItems = 1) List<PropertyDefinition> properties) {}

    @Schema(requiredProperties = {"name", "kind", "required"})
    public record PropertyDefinition(String name, PropertyKind kind, boolean required,
        @Schema(description = "A non-empty list of distinct labels for choice properties only.")
        List<String> options) {}

    @Schema(requiredProperties = {"name", "source", "target", "min"})
    public record RelationDefinition(String name,
        @Schema(description = "Source type name in this draft.") String source,
        @Schema(description = "Target type name in this draft.") String target,
        @Schema(minimum = "0", maximum = "2147483647") int min,
        @Schema(minimum = "0", maximum = "2147483647", description = "Inclusive limit per source. Omit for no limit.")
        @JsonInclude(JsonInclude.Include.NON_NULL) Integer max,
        @JsonInclude(JsonInclude.Include.NON_NULL) List<RelationExample> examples) {}
}
