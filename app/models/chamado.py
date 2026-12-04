from app.extensions import db
from datetime import datetime, timezone

class Chamado(db.Model):
    
    __tablename__ = "chamados"
    
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(150), nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    categoria = db.Column(db.String(50), nullable=False) # "TI" "Manutenção" "Predial"
    prioridade = db.Column(db.String(20), nullable=False) # "Baixa" "Média" "Alta"
    status = db.Column(db.String(30), nullable=False, default="Aberto") # 'Aberto' 'Em Andamento' 'Concluído'
    nota_resolucao = db.Column(db.Text, nullable=True)
    criado_em = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)