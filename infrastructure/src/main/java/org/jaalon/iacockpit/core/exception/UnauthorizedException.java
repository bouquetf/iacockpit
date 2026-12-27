package org.jaalon.iacockpit.core.exception;

public class UnauthorizedException extends RuntimeException {
    @java.io.Serial
    private static final long serialVersionUID = -3478521948128253223L;

    public UnauthorizedException(String message) {
        super(message);
    }
}
