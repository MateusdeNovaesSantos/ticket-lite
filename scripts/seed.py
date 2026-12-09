from datetime import datetime, timezone
from pathlib import Path
import sys

# Garante que a raiz do projeto esteja no PYTHONPATH ao rodar `python scripts/seed.py`
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app import create_app
from app.extensions import db
from app.models import Ticket, User


def seed() -> None:
    app = create_app()

    with app.app_context():
        solicitante = db.session.scalar(
            db.select(User).where(User.username == "solicitante")
        )
        if not solicitante:
            solicitante = User(
                username="solicitante",
                email="solicitante@ticketlite.local",
                role=User.ROLE_SOLICITANTE,
                is_active=True,
            )
            solicitante.set_password("123456")
            db.session.add(solicitante)

        tecnico = db.session.scalar(
            db.select(User).where(User.username == "tecnico")
        )
        if not tecnico:
            tecnico = User(
                username="tecnico",
                email="tecnico@ticketlite.local",
                role=User.ROLE_TECNICO,
                is_active=True,
            )
            tecnico.set_password("123456")
            db.session.add(tecnico)

        db.session.flush()

        existing_tickets = db.session.scalar(db.select(db.func.count(Ticket.id)))
        if existing_tickets == 0:
            tickets = [
                Ticket(
                    title="Impressora da recepção não responde",
                    description="Fila de impressão travada desde as 08h.",
                    priority=Ticket.PRIORITY_ALTA,
                    status=Ticket.STATUS_ABERTO,
                    requester_id=solicitante.id,
                ),
                Ticket(
                    title="Lentidão no acesso ao sistema interno",
                    description="Telas demorando mais de 15 segundos para carregar.",
                    priority=Ticket.PRIORITY_MEDIA,
                    status=Ticket.STATUS_EM_ANDAMENTO,
                    requester_id=solicitante.id,
                    technician_id=tecnico.id,
                ),
                Ticket(
                    title="Troca de teclado na sala 02",
                    description="Tecla Enter com mau contato.",
                    priority=Ticket.PRIORITY_BAIXA,
                    status=Ticket.STATUS_CONCLUIDO,
                    resolution_notes="Teclado substituído por unidade nova em estoque.",
                    requester_id=solicitante.id,
                    technician_id=tecnico.id,
                    closed_at=datetime.now(timezone.utc),
                ),
            ]
            db.session.add_all(tickets)

        db.session.commit()
        print("Seed concluído com sucesso!")
        print("Usuários de teste (senha: 123456):")
        print("  - solicitante / solicitante@ticketlite.local")
        print("  - tecnico     / tecnico@ticketlite.local")


if __name__ == "__main__":
    seed()