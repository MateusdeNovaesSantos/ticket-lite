import os
from flask import Flask

from app.extensions import db, login_manager, migrate
from config import config_by_name


def create_app(config_name: str | None = None) -> Flask:
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, config_by_name["development"]))

    # Inicializa extensões
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Importa modelos para que o Flask-Migrate (Alembic) detecte as tabelas
    from app.models import Ticket, User  # noqa: F401

    @login_manager.user_loader
    def load_user(user_id: str) -> User | None:
        return db.session.get(User, int(user_id))

    from app.blueprints import register_blueprints
    from app.errors.handlers import register_error_handlers

    register_error_handlers(app)
    register_blueprints(app)

    return app