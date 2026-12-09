from flask import Blueprint, abort, render_template, request, send_file
from flask_login import login_required

from app.decorators.permissions import role_required
from app.models import User
from app.services import report_service

reports_bp = Blueprint("reports", __name__, url_prefix="/reports")


@reports_bp.route("/", methods=["GET"])
@login_required
@role_required(User.ROLE_TECNICO)
def index():
    start_date = request.args.get("start_date") or None
    end_date = request.args.get("end_date") or None
    status = request.args.get("status") or None

    tickets = report_service.query_tickets_for_report(
        start_date=start_date,
        end_date=end_date,
        status=status,
    )

    return render_template(
        "reports/index.html",
        tickets=tickets,
        filters={
            "start_date": start_date,
            "end_date": end_date,
            "status": status,
        },
    )


@reports_bp.route("/export/<string:fmt>", methods=["GET"])
@login_required
@role_required(User.ROLE_TECNICO)
def export_report(fmt: str):
    start_date = request.args.get("start_date") or None
    end_date = request.args.get("end_date") or None
    status = request.args.get("status") or None

    tickets = report_service.query_tickets_for_report(
        start_date=start_date,
        end_date=end_date,
        status=status,
    )

    fmt = fmt.lower()
    if fmt == "csv":
        buffer = report_service.generate_csv(tickets)
        return send_file(
            buffer,
            mimetype="text/csv; charset=utf-8",
            as_attachment=True,
            download_name="relatorio_tickets.csv",
        )

    if fmt == "xlsx":
        buffer = report_service.generate_xlsx(tickets)
        return send_file(
            buffer,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name="relatorio_tickets.xlsx",
        )

    if fmt == "pdf":
        buffer = report_service.generate_pdf(tickets)
        return send_file(
            buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name="relatorio_tickets.pdf",
        )

    abort(400)