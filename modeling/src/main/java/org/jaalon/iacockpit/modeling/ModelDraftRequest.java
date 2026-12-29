package org.jaalon.iacockpit.modeling;

import org.eclipse.microprofile.openapi.annotations.media.Schema;

import java.util.List;

@Schema(requiredProperties = {"name", "types"})
public record ModelDraftRequest(String name, @Schema(minItems = 1) List<TypeDefinition> types) {
    @Schema(requiredProperties = {"name", "properties"})
    public record TypeDefinition(String name, @Schema(minItems = 1) List<PropertyDefinition> properties) {}

    @Schema(requiredProperties = {"name", "kind", "required"})
    public record PropertyDefinition(String name, PropertyKind kind, boolean required,
        @Schema(description = "A non-empty list of distinct labels for choice properties only.")
        List<String> options) {}
}
