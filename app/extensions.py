from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

db = SQLAlchemy()
migrate = Migrate()

login_maneger = LoginManager()
login_maneger.login_view = "auth.login"
login_maneger.login_message = "Faça login para acessar esta página."