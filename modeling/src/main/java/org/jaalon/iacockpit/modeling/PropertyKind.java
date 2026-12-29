package org.jaalon.iacockpit.modeling;

import com.fasterxml.jackson.annotation.JsonProperty;

public enum PropertyKind {
    @JsonProperty("text") TEXT,
    @JsonProperty("number") NUMBER,
    @JsonProperty("date") DATE,
    @JsonProperty("choice") CHOICE
}
