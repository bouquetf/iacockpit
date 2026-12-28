package org.jaalon.iacockpit;

import jakarta.validation.constraints.NotNull;
import org.eclipse.microprofile.openapi.annotations.media.Schema;

import java.util.List;
import java.util.UUID;

public record TrackingSnapshot(@NotNull UUID projectId, long collectedAt, long baselineAt,
                               @NotNull List<TrackingPlan> baseline, @NotNull List<TrackingStory> stories) {

    public record TrackingPlan(@NotNull String id, @NotNull List<String> criteria,
                               @NotNull List<String> dependencies, @NotNull List<String> milestones,
                               List<String> tasks, boolean deferred) {}

    public record TrackingEvidence(@NotNull String name, @NotNull String digest, List<String> mentions) {}

    public record TrackingStory(@NotNull TrackingPlan plan, String cycle, Integer attempt, String revision,
                                @NotNull List<String> completed, @NotNull List<String> receipts, String audit,
                                String verdict, String checks, Boolean integrated, String preview,
                                Long expiresAt, @NotNull List<TrackingEvidence> evidence,
                                String baseRevision, String integrationRevision,
                                @Schema(description = "Cycle verdict without a confirmed revision. Mutually exclusive with verdict.")
                                String cycleVerdict) {}
}
