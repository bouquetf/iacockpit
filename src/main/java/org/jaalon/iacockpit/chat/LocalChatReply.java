package org.jaalon.iacockpit.chat;

import org.eclipse.microprofile.openapi.annotations.media.Schema;

public record LocalChatReply(@Schema(required = true) String model, @Schema(required = true) String answer) {}
