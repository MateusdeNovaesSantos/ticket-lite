from flask import render_template, flash, redirect, url_for, request
from flask_login import login_user, logout_user, current_user
from app.extensions import db
from app.models import Usuario
from app.blueprints.auth import bp_auth


@bp_auth.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if current_user.is_authenticated:
        return redirect(url_for("chamados.painel"))
    
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")
        perfil = request.form.get("perfil", "solicitante").lower()
        
        if perfil not in ("solicitante", "tecnico"):
            perfil = "solicitante"
        
        if Usuario.query.filter_by(email=email).first():
            flash("Este email já está cadastrado.", "danger")
            return redirect(url_for('auth.cadastro'))
        
        novo_usuario = usuario(nome=nome, email=email, perfil=perfil)
        novo_usuario.set_senha(senha)
        
        db.session.add(novo_usuario)
        db.session.commit()
    
        flash("Cadastro realizado com sucesso! Faça login.", "success")
        return redirect(url_for("auth.login"))
    
    return render_template("auth/cadastro.html")

@bp_auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
            return redirect(url_for("chamados.painel"))
    
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")
        
        usuario = Usuario.query.filter_by(email=email).first()
        
        if usuario and usuario.check_senha(senha):
            login_user(usuario)
            return redirect(url_for("chamados.painel"))
        
        flash("E-mail ou senha inválidos.", "danger")
    
    return render_template("auth/login.html") 

@bp_auth.route('/logout', methods=['GET'])
def logout():
    logout_user()
    flash("Sessão encerrada.", "info")
    return redirect(url_for("auth.login"))