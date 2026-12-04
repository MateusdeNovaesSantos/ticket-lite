from flask import Flask
from config import Config
from app.extensions import db, migrate, login_maneger
from app.models import Usuario
import os

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "chave-secreta-dev-chamadolite")
    
    db.init_app(app)
    migrate.init_app(app, db)
    login_maneger.init_app(app)
    
    @login_maneger.user_loader
    def loader_user(user_id):
        return db.session.get(Usuario, int(user_id))
    
    # Registra Blueprints
    from app.blueprints.auth import bp_auth
    from app.blueprints.chamados import bp_chamados

    app.register_blueprint(bp_auth)
    app.register_blueprint(bp_chamados)
    
    return app