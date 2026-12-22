package org.jaalon.iacockpit.core;

import jakarta.ws.rs.BadRequestException;
import jakarta.ws.rs.WebApplicationException;
import java.util.regex.Pattern;

public final class IfMatch {
    private static final Pattern REVISION = Pattern.compile("[0-9]+|\"[0-9]+\"");

    private IfMatch() {}

    public static long parseRevision(String ifMatch) {
        if (ifMatch == null || ifMatch.isBlank()) {
            throw new WebApplicationException("If-Match is required", 428);
        }
        if (!REVISION.matcher(ifMatch).matches()) {
            throw new BadRequestException("Invalid ETag format");
        }
        int offset = ifMatch.charAt(0) == '"' ? 1 : 0;
        try {
            return Long.parseLong(ifMatch, offset, ifMatch.length() - offset, 10);
        } catch (NumberFormatException overflow) {
            throw new BadRequestException("Invalid ETag format", overflow);
        }
    }
}
