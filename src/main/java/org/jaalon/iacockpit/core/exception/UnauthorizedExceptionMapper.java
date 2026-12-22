package org.jaalon.iacockpit.core.exception;

import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.ws.rs.core.Response;
import jakarta.ws.rs.ext.ExceptionMapper;
import jakarta.ws.rs.ext.Provider;
import java.net.URI;

@Provider
public class UnauthorizedExceptionMapper implements ExceptionMapper<UnauthorizedException> {

    @Override
    public Response toResponse(UnauthorizedException exception) {
        ProblemDetail problemDetail = new ProblemDetail();
        problemDetail.setType(URI.create("https://iacockpit.jaalon.org/errors/unauthorized"));
        problemDetail.setTitle("Forbidden");
        problemDetail.setStatus(Response.Status.FORBIDDEN.getStatusCode());
        problemDetail.setDetail(exception.getMessage());

        return Response.status(Response.Status.FORBIDDEN)
                .entity(problemDetail)
                .type("application/problem+json")
                .build();
    }

    public static class ProblemDetail {
        private URI type;
        private String title;
        private int status;
        private String detail;
        private URI instance;

        public URI getType() { return type; }
        public void setType(URI type) { this.type = type; }
        public String getTitle() { return title; }
        public void setTitle(String title) { this.title = title; }
        public int getStatus() { return status; }
        public void setStatus(int status) { this.status = status; }
        @JsonProperty("detail")
        public String getDetail() { return detail; }
        public void setDetail(String detail) { this.detail = detail; }
        @JsonProperty("instance")
        public URI getInstance() { return instance; }
        @JsonProperty("instance")
        public void setInstance(URI instance) { this.instance = instance; }
    }
}
