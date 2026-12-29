package org.jaalon.iacockpit.gateway;

import org.jaalon.iacockpit.action.ActionResource;
import org.jaalon.iacockpit.action.ActionService;
import org.jaalon.iacockpit.core.contract.ProjectReferences;
import org.jaalon.iacockpit.modeling.ModelDraftResource;
import org.jaalon.iacockpit.modeling.ModelDraftService;
import org.jaalon.iacockpit.project.ProjectResource;
import org.jaalon.iacockpit.project.ProjectService;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;

import java.io.IOException;
import java.lang.classfile.ClassFile;
import java.lang.classfile.constantpool.Utf8Entry;
import java.util.List;
import java.util.Objects;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.*;

class GatewayBoundaryTest {
    @Test
    void routesCannotUsePersistenceOrAuthorizationAdaptersDirectly() throws IOException {
        for (var route : List.of(ProjectResource.class, ActionResource.class, ModelDraftResource.class)) {
            var references = references(route);
            for (String forbidden : List.of("Repository", "jakarta/persistence/EntityManager", "org/hibernate/",
                    "java/sql/", "javax/sql/", "AuthorizationService", "ActorProvider", "IdempotencyService")) {
                assertFalse(references.stream().anyMatch(name -> name.contains(forbidden)),
                    () -> route.getName() + " directly references " + forbidden);
            }
        }
    }

    @Test
    void servicesDependOnTheGatewayAndShareOnlyTheProjectPort() throws IOException {
        var drafts = references(ModelDraftService.class);
        assertTrue(drafts.contains(SecurityGateway.class.descriptorString()));
        assertTrue(drafts.contains(ProjectReferences.class.descriptorString()));
        assertFalse(drafts.stream().anyMatch(name -> name.contains("org/jaalon/iacockpit/project/")));
        var actions = references(ActionService.class);
        var projects = references(ProjectService.class);
        assertFalse(actions.stream().anyMatch(name -> name.contains("org/jaalon/iacockpit/project/")));
        assertFalse(projects.stream().anyMatch(name -> name.contains("org/jaalon/iacockpit/action/")));
        assertTrue(actions.contains(ProjectReferences.class.descriptorString()));
        assertTrue(actions.contains(SecurityGateway.class.descriptorString()));
        assertTrue(projects.contains(SecurityGateway.class.descriptorString()));
    }

    static Stream<Arguments> projectPortCases() {
        return Stream.of(
            Arguments.of(ProjectService.class, true),
            Arguments.of(ActionService.class, false));
    }

    @ParameterizedTest
    @MethodSource("projectPortCases")
    void onlyProjectServiceImplementsTheProjectPort(Class<?> service, boolean implementsPort) {
        assertEquals(implementsPort, ProjectReferences.class.isAssignableFrom(service));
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
