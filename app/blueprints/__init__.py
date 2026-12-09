from flask import Flask, redirect, url_for
from flask_login import current_user

from app.blueprints.auth import auth_bp
from app.blueprints.reports import reports_bp
from app.blueprints.tickets import tickets_bp


def register_blueprints(app: Flask) -> None:
    app.register_blueprint(auth_bp)
    app.register_blueprint(tickets_bp)
    app.register_blueprint(reports_bp)

    @app.route("/")
    def index():
        if current_user.is_authenticated:
            return redirect(url_for("tickets.painel"))
        return redirect(url_for("auth.login"))