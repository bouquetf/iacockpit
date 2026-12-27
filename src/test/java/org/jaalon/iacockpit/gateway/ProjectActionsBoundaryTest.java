package org.jaalon.iacockpit.gateway;

import org.jaalon.iacockpit.ProjectActionsResource;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.lang.classfile.ClassFile;
import java.lang.classfile.constantpool.Utf8Entry;
import java.util.List;
import java.util.Objects;

import static org.junit.jupiter.api.Assertions.assertFalse;

class ProjectActionsBoundaryTest {
    @Test
    void projectActionsCannotUsePersistenceOrAuthorizationAdaptersDirectly() throws IOException {
        var route = ProjectActionsResource.class;
        var forbidden = List.of("Repository", "jakarta/persistence/EntityManager", "org/hibernate/",
            "java/sql/", "javax/sql/", "AuthorizationService", "ActorProvider", "IdempotencyService");
        try (var input = Objects.requireNonNull(route.getResourceAsStream(route.getSimpleName() + ".class"))) {
            for (var entry : ClassFile.of().parse(input.readAllBytes()).constantPool()) {
                if (entry instanceof Utf8Entry text) {
                    assertFalse(forbidden.stream().anyMatch(text.stringValue()::contains),
                        () -> route.getName() + " directly references " + text.stringValue());
                }
            }
        }
    }
}
