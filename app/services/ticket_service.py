from datetime import datetime, timezone

from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models import Ticket, User
from app.schemas.ticket_schema import TicketCreateSchema, TicketUpdateSchema


def list_tickets_for_user(
    user: User,
    status: str | None = None,
    priority: str | None = None,
    search: str | None = None,
) -> list[Ticket]:
    stmt = (
        db.select(Ticket)
        .options(joinedload(Ticket.requester), joinedload(Ticket.technician))
        .order_by(Ticket.created_at.desc())
    )

    if not user.is_technician:
        stmt = stmt.where(Ticket.requester_id == user.id)

    if status in Ticket.VALID_STATUSES:
        stmt = stmt.where(Ticket.status == status)

    if priority in Ticket.VALID_PRIORITIES:
        stmt = stmt.where(Ticket.priority == priority)

    if search:
        stmt = stmt.where(Ticket.title.ilike(f"%{search.strip()}%"))

    return list(db.session.scalars(stmt).all())


def get_ticket_summary(user: User) -> dict[str, int]:
    stmt = db.select(Ticket.status, db.func.count(Ticket.id)).group_by(Ticket.status)
    if not user.is_technician:
        stmt = stmt.where(Ticket.requester_id == user.id)

    rows = db.session.execute(stmt).all()
    counts = {
        Ticket.STATUS_ABERTO: 0,
        Ticket.STATUS_EM_ANDAMENTO: 0,
        Ticket.STATUS_CONCLUIDO: 0,
    }
    for status_name, total in rows:
        if status_name in counts:
            counts[status_name] = total

    counts["total"] = sum(counts.values())
    return counts


def create_ticket(payload: TicketCreateSchema, requester: User) -> Ticket:
    ticket = Ticket(
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        status=Ticket.STATUS_ABERTO,
        requester_id=requester.id,
    )

    try:
        db.session.add(ticket)
        db.session.commit()
        return ticket
    except Exception:
        db.session.rollback()
        raise


def update_ticket(
    ticket_id: int,
    payload: TicketUpdateSchema,
    technician: User,
) -> Ticket | None:
    ticket = db.session.get(Ticket, ticket_id)
    if not ticket:
        return None

    ticket.status = payload.status
    ticket.resolution_notes = payload.resolution_notes
    ticket.technician_id = technician.id

    if payload.status == Ticket.STATUS_CONCLUIDO:
        ticket.closed_at = ticket.closed_at or datetime.now(timezone.utc)
    else:
        ticket.closed_at = None

    try:
        db.session.commit()
        return ticket
    except Exception:
        db.session.rollback()
        raise