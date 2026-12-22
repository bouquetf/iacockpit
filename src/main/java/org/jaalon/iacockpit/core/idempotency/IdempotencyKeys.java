package org.jaalon.iacockpit.core.idempotency;

import jakarta.ws.rs.BadRequestException;

public final class IdempotencyKeys {
    private IdempotencyKeys() {}

    public static void validate(String key) {
        if (key == null || key.isBlank() || key.codePointCount(0, key.length()) > 255) {
            throw new BadRequestException("Idempotency-Key must be non-blank and at most 255 characters");
        }
    }
}
