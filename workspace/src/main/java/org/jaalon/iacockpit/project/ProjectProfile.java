package org.jaalon.iacockpit.project;

import java.util.List;
import java.util.UUID;

// A single commit pins the workflow and both embedded agent definitions.
public record ProjectProfile(String revision, Manifest manifest) {

    @org.eclipse.microprofile.openapi.annotations.media.Schema(name = "ProfileDefinition")
    public record Manifest(String name, UUID projectId, List<String> steps, String review,
                           String decision, Agent proposer, Agent verifier) {}

    @org.eclipse.microprofile.openapi.annotations.media.Schema(name = "ProfileAgent")
    public record Agent(String id, String capability, String input, String output,
                        String resource, String skill, String model, String harness) {}
}
