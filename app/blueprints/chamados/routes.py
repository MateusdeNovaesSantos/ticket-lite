from flask import render_template
from flask_login import login_required
from app.models.chamado import Chamado
from app.utils.decorators import tecnico_requerido
from . import bp_chamados

@bp_chamados.route('/', methods=["GET"])
@bp_chamados.route('/painel', methods=["GET"])
@login_required
def painel():
    return render_template(
        "chamados/painel.html",
    )

@bp_chamados.route('/chamados/novo', methods=["POST"])
@login_required
def novo_chamado():
    return

@bp_chamados.route('/chamados/<int:id>/status', methods=["POST"])
@login_required
@tecnico_requerido
def atualizar_status():
    return

@bp_chamados.route("/chamados/<int:id>/excluir", methods=["POST"])
@login_required
def excluir_chamado(id):
    return