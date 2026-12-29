package org.jaalon.iacockpit.gateway;

import org.jaalon.iacockpit.core.contract.ProjectReferences;
import org.jaalon.iacockpit.modeling.ModelDraftResource;
import org.jaalon.iacockpit.modeling.ModelDraftService;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.lang.classfile.ClassFile;
import java.lang.classfile.constantpool.Utf8Entry;
import java.util.List;
import java.util.Objects;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class ModelDraftBoundaryTest {
    @Test
    void modelDraftsCannotUsePersistenceOrAuthorizationAdaptersDirectly() throws IOException {
        var route = ModelDraftResource.class;
        var references = references(route);
        for (String forbidden : List.of("Repository", "jakarta/persistence/EntityManager", "org/hibernate/",
                "java/sql/", "javax/sql/", "AuthorizationService", "ActorProvider", "IdempotencyService")) {
            assertFalse(references.stream().anyMatch(name -> name.contains(forbidden)),
                () -> route.getName() + " directly references " + forbidden);
        }
    }

    @Test
    void modelDraftServiceDependsOnTheGatewayAndUsesOnlyTheProjectPort() throws IOException {
        var drafts = references(ModelDraftService.class);
        assertTrue(drafts.contains(SecurityGateway.class.descriptorString()));
        assertTrue(drafts.contains(ProjectReferences.class.descriptorString()));
        assertFalse(drafts.stream().anyMatch(name -> name.contains("org/jaalon/iacockpit/project/")));
    }

    private static List<String> references(Class<?> type) throws IOException {
        try (var input = Objects.requireNonNull(type.getResourceAsStream(type.getSimpleName() + ".class"))) {
            var model = ClassFile.of().parse(input.readAllBytes());
            var entries = new java.util.ArrayList<String>();
            for (var entry : model.constantPool()) {
                if (entry instanceof Utf8Entry text) entries.add(text.stringValue());
            }
            return entries;
        }
    }
}
