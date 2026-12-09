from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from pydantic import ValidationError

from app.schemas.auth_schema import LoginSchema, RegisterSchema
from app.services import auth_service

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("tickets.painel"))

    if request.method == "POST":
        try:
            payload = LoginSchema(
                identifier=request.form.get("identifier", ""),
                password=request.form.get("password", ""),
                remember=bool(request.form.get("remember")),
            )
        except ValidationError as err:
            flash(err.errors()[0]["msg"], "danger")
            return render_template("auth/login.html"), 400

        user = auth_service.authenticate_user(payload.identifier, payload.password)
        if not user:
            flash("Usuário/e-mail ou senha inválidos.", "danger")
            return render_template("auth/login.html"), 401

        login_user(user, remember=payload.remember)
        next_page = request.args.get("next")
        return redirect(next_page or url_for("tickets.painel"))

    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("tickets.painel"))

    if request.method == "POST":
        try:
            payload = RegisterSchema(
                username=request.form.get("username", ""),
                email=request.form.get("email", ""),
                password=request.form.get("password", ""),
                confirm_password=request.form.get("confirm_password", ""),
                role=request.form.get("role", "solicitante"),
            )
        except ValidationError as err:
            flash(err.errors()[0]["msg"], "danger")
            return render_template("auth/register.html"), 400

        try:
            auth_service.register_user(payload)
        except ValueError as err:
            flash(str(err), "danger")
            return render_template("auth/register.html"), 409

        flash("Conta criada com sucesso! Faça login para continuar.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Sessão encerrada com segurança.", "info")
    return redirect(url_for("auth.login"))