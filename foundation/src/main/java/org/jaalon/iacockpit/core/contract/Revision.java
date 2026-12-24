package org.jaalon.iacockpit.core.contract;

public record Revision(long value) {
    public Revision {
        if (value < 0) throw new IllegalArgumentException("Negative revision");
    }
}
