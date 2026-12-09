import csv
from datetime import datetime, time, timezone
from io import BytesIO, StringIO

from flask import render_template
from openpyxl import Workbook
from openpyxl.styles import Font
from sqlalchemy.orm import joinedload
from xhtml2pdf import pisa

from app.extensions import db
from app.models import Ticket


def _parse_date(date_str: str | None) -> datetime | None:
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        return None


def _format_dt(value: datetime | None) -> str:
    if not value:
        return "-"
    return value.strftime("%d/%m/%Y %H:%M")


def query_tickets_for_report(
    start_date: str | None = None,
    end_date: str | None = None,
    status: str | None = None,
) -> list[Ticket]:
    stmt = (
        db.select(Ticket)
        .options(joinedload(Ticket.requester), joinedload(Ticket.technician))
        .order_by(Ticket.created_at.desc())
    )

    start_dt = _parse_date(start_date)
    if start_dt:
        start_utc = datetime.combine(start_dt.date(), time.min, tzinfo=timezone.utc)
        stmt = stmt.where(Ticket.created_at >= start_utc)

    end_dt = _parse_date(end_date)
    if end_dt:
        end_utc = datetime.combine(end_dt.date(), time.max, tzinfo=timezone.utc)
        stmt = stmt.where(Ticket.created_at <= end_utc)

    if status in Ticket.VALID_STATUSES:
        stmt = stmt.where(Ticket.status == status)

    return list(db.session.scalars(stmt).all())


def generate_csv(tickets: list[Ticket]) -> BytesIO:
    text_stream = StringIO()
    writer = csv.writer(text_stream, delimiter=";")

    writer.writerow(
        [
            "ID",
            "Título",
            "Prioridade",
            "Status",
            "Solicitante",
            "Técnico",
            "Criado em",
            "Concluído em",
            "Notas de Resolução",
        ]
    )

    for ticket in tickets:
        writer.writerow(
            [
                ticket.id,
                ticket.title,
                ticket.priority,
                ticket.status,
                ticket.requester.username if ticket.requester else "-",
                ticket.technician.username if ticket.technician else "-",
                _format_dt(ticket.created_at),
                _format_dt(ticket.closed_at),
                ticket.resolution_notes or "",
            ]
        )

    # utf-8-sig adiciona BOM para o Excel no Windows reconhecer acentos automaticamente
    binary_stream = BytesIO(text_stream.getvalue().encode("utf-8-sig"))
    binary_stream.seek(0)
    return binary_stream


def generate_xlsx(tickets: list[Ticket]) -> BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = "Tickets"

    headers = [
        "ID",
        "Título",
        "Prioridade",
        "Status",
        "Solicitante",
        "Técnico",
        "Criado em",
        "Concluído em",
        "Notas de Resolução",
    ]
    ws.append(headers)

    bold_font = Font(bold=True)
    for cell in ws[1]:
        cell.font = bold_font

    for ticket in tickets:
        ws.append(
            [
                ticket.id,
                ticket.title,
                ticket.priority,
                ticket.status,
                ticket.requester.username if ticket.requester else "-",
                ticket.technician.username if ticket.technician else "-",
                _format_dt(ticket.created_at),
                _format_dt(ticket.closed_at),
                ticket.resolution_notes or "",
            ]
        )

    for column_cells in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in column_cells)
        col_letter = column_cells[0].column_letter
        ws.column_dimensions[col_letter].width = min(max_len + 4, 45)

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def generate_pdf(tickets: list[Ticket]) -> BytesIO:
    html_content = render_template(
        "reports/pdf_template.html",
        tickets=tickets,
        generated_at=datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC"),
    )

    output = BytesIO()
    pisa_status = pisa.CreatePDF(src=html_content, dest=output, encoding="utf-8")
    if pisa_status.err:
        raise RuntimeError("Erro ao gerar PDF do relatório de tickets.")

    output.seek(0)
    return output