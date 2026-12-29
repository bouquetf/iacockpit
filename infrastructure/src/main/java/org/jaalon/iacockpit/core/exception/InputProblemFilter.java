package org.jaalon.iacockpit.core.exception;

import jakarta.ws.rs.container.ContainerRequestContext;
import jakarta.ws.rs.container.ContainerResponseContext;
import jakarta.ws.rs.container.ContainerResponseFilter;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.ext.Provider;

@Provider
@ReportInputProblems
public class InputProblemFilter implements ContainerResponseFilter {
    @Override
    public void filter(ContainerRequestContext request, ContainerResponseContext response) {
        // Only normalize client errors on the annotated commands, after exception mapping.
        if (response.getStatus() == 400) {
            response.getHeaders().remove("validation-exception");
            var problem = response.getEntity() instanceof InputProblem input ? input : InputProblem.INVALID;
            response.setEntity(problem, null, MediaType.valueOf("application/problem+json"));
        }
    }
}
