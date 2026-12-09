from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from pydantic import ValidationError

from app.decorators.permissions import role_required
from app.models import User
from app.schemas.ticket_schema import TicketCreateSchema, TicketUpdateSchema
from app.services import ticket_service

tickets_bp = Blueprint("tickets", __name__, url_prefix="/tickets")


@tickets_bp.route("/", methods=["GET"])
@login_required
def painel():
    status = request.args.get("status") or None
    priority = request.args.get("priority") or None
    search = request.args.get("q") or None

    tickets = ticket_service.list_tickets_for_user(
        user=current_user,
        status=status,
        priority=priority,
        search=search,
    )
    summary = ticket_service.get_ticket_summary(user=current_user)

    return render_template(
        "tickets/painel.html",
        tickets=tickets,
        summary=summary,
        filters={"status": status, "priority": priority, "q": search},
    )


@tickets_bp.route("/novo", methods=["POST"])
@login_required
def create_ticket():
    try:
        payload = TicketCreateSchema(
            title=request.form.get("title", ""),
            description=request.form.get("description", ""),
            priority=request.form.get("priority", "media"),
        )
    except ValidationError as err:
        flash(err.errors()[0]["msg"], "danger")
        return redirect(url_for("tickets.painel"))

    ticket_service.create_ticket(payload=payload, requester=current_user)
    flash("Ticket aberto com sucesso!", "success")
    return redirect(url_for("tickets.painel"))


@tickets_bp.route("/<int:ticket_id>/atualizar", methods=["POST"])
@login_required
@role_required(User.ROLE_TECNICO)
def update_ticket(ticket_id: int):
    try:
        payload = TicketUpdateSchema(
            status=request.form.get("status", ""),
            resolution_notes=request.form.get("resolution_notes") or None,
        )
    except ValidationError as err:
        flash(err.errors()[0]["msg"], "danger")
        return redirect(url_for("tickets.painel"))

    updated = ticket_service.update_ticket(
        ticket_id=ticket_id,
        payload=payload,
        technician=current_user,
    )
    if not updated:
        flash("Ticket não encontrado.", "warning")
    else:
        flash(f"Ticket #{ticket_id} atualizado com sucesso.", "success")

    return redirect(url_for("tickets.painel"))