from flask import Blueprint

bp_chamados = Blueprint("chamados", __name__, url_prefix="/")

from app.blueprints.chamados import routes