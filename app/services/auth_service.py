from sqlalchemy import or_

from app.extensions import db
from app.models import User
from app.schemas.auth_schema import RegisterSchema


def authenticate_user(identifier: str, password: str) -> User | None:
    normalized = identifier.strip().lower()

    user = db.session.scalar(
        db.select(User).where(
            or_(User.username == normalized, User.email == normalized)
        )
    )
    if not user or not user.is_active:
        return None

    if not user.check_password(password):
        return None

    return user


def register_user(payload: RegisterSchema) -> User:
    existing_username = db.session.scalar(
        db.select(User.id).where(User.username == payload.username)
    )
    if existing_username:
        raise ValueError("Este username já está em uso.")

    existing_email = db.session.scalar(
        db.select(User.id).where(User.email == payload.email)
    )
    if existing_email:
        raise ValueError("Este e-mail já está cadastrado.")

    user = User(
        username=payload.username,
        email=payload.email,
        role=payload.role,
        is_active=True,
    )
    user.set_password(payload.password)

    try:
        db.session.add(user)
        db.session.commit()
        return user
    except Exception:
        db.session.rollback()
        raise