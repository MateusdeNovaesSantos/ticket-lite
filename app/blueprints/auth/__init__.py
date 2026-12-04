from flask import Blueprint

bp_auth = Blueprint("auth", __name__, url_prefix="/")

from app.blueprints.auth import routes