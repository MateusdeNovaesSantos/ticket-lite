from flask_login import UserMixin
from app.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash

class Usuario(UserMixin, db.Model):
    __tablename__ = "usuarios"
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    perfil = db.Column(db.String(20), nullable=False, default="solicitante") # solicitante ou tecnico
        
    chamados = db.relationship("Chamado", backref="autor", lazy=True)
        
    def set_senha(self, senha: str) -> None:
        self.senha_hash = generate_password_hash(senha)
        
    def check_senha(self, senha: str) -> bool:
        return check_password_hash(self.senha_hash, senha)
    
    @property
    def is_tecnico(self) -> bool:
        return self.perfil == "tecnico"