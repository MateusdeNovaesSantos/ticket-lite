from datetime import datetime, timezone

from app.extensions import db


class Ticket(db.Model):
    __tablename__ = "tickets"

    PRIORITY_BAIXA = "baixa"
    PRIORITY_MEDIA = "media"
    PRIORITY_ALTA = "alta"
    VALID_PRIORITIES = (PRIORITY_BAIXA, PRIORITY_MEDIA, PRIORITY_ALTA)

    STATUS_ABERTO = "aberto"
    STATUS_EM_ANDAMENTO = "em_andamento"
    STATUS_CONCLUIDO = "concluido"
    VALID_STATUSES = (STATUS_ABERTO, STATUS_EM_ANDAMENTO, STATUS_CONCLUIDO)

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    priority = db.Column(db.String(20), nullable=False, default=PRIORITY_MEDIA)
    status = db.Column(
        db.String(20),
        nullable=False,
        default=STATUS_ABERTO,
        index=True,
    )
    resolution_notes = db.Column(db.Text, nullable=True)

    requester_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    technician_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    closed_at = db.Column(db.DateTime(timezone=True), nullable=True)

    # Relacionamentos
    requester = db.relationship(
        "User",
        foreign_keys=[requester_id],
        back_populates="requested_tickets",
    )
    technician = db.relationship(
        "User",
        foreign_keys=[technician_id],
        back_populates="assigned_tickets",
    )

    def __repr__(self) -> str:
        return f"<Ticket id={self.id} title={self.title!r} status={self.status!r}>"