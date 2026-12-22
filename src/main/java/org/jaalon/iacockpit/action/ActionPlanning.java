package org.jaalon.iacockpit.action;

import jakarta.persistence.*;
import java.time.LocalDate;
import java.util.UUID;

@Entity
@Table(name = "action_planning")
public class ActionPlanning {

    @Id
    @Column(name = "action_id")
    public UUID actionId;

    @OneToOne
    @MapsId
    @JoinColumn(name = "action_id")
    public Action action;

    @Column(name = "planned_date")
    public LocalDate plannedDate;

    public String timezone;

    public String precision;

    @Column(name = "status")
    public String status;

    public ActionPlanning() {
    }

    public ActionPlanning(Action action, LocalDate plannedDate, String timezone, String precision, String status) {
        this.action = action;
        this.actionId = action.id;
        this.plannedDate = plannedDate;
        this.timezone = timezone;
        this.precision = precision;
        this.status = status;
    }
}
