package org.jaalon.iacockpit.project;

import jakarta.persistence.Column;
import jakarta.persistence.Embeddable;
import jakarta.persistence.EmbeddedId;
import jakarta.persistence.Entity;
import jakarta.persistence.Table;
import java.util.UUID;
import org.hibernate.annotations.Immutable;
import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.type.SqlTypes;

@Entity
@Immutable
@Table(name = "instruction_journal")
class InstructionEntry {
    @Embeddable
    record Key(@Column(name = "project_id") UUID project, @Column(name = "attempt_id") UUID attempt) {}

    @EmbeddedId
    Key id;

    @JdbcTypeCode(SqlTypes.JSON)
    @Column(nullable = false)
    InstructionService.Journal journal;

    protected InstructionEntry() {}

    InstructionEntry(Key id, InstructionService.Journal journal) {
        this.id = id;
        this.journal = journal;
    }
}
