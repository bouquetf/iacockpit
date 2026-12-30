package org.jaalon.iacockpit.modeling;

import org.eclipse.microprofile.openapi.annotations.media.Schema;

import java.util.List;

@Schema(requiredProperties = {"source", "targets"}, description = "Local example labels for one source and its distinct targets.")
public record RelationExample(String source, List<String> targets) {
    RelationExample trimmed() {
        return new RelationExample(source.strip(), targets.stream().map(String::strip).toList());
    }
}
