package org.jaalon.iacockpit.core.idempotency;

import jakarta.ws.rs.core.Response;
import java.net.URI;

public record IdempotentResult(int status, String body, Headers headers) {

    public record Headers(Long revision, URI location) {}

    public Response toResponse() {
        var response = Response.status(status);
        if (body != null) response.entity(body);
        if (headers.revision() != null) response.tag(headers.revision().toString());
        if (headers.location() != null) response.location(headers.location());
        return response.build();
    }
}
