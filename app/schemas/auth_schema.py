import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

USERNAME_REGEX = re.compile(r"^[a-zA-Z0-9_.-]+$")
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class LoginSchema(BaseModel):
    identifier: str = Field(..., min_length=3, max_length=120)
    password: str = Field(..., min_length=1, max_length=128)
    remember: bool = False

    @field_validator("identifier")
    @classmethod
    def normalize_identifier(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if len(cleaned) < 3:
            raise ValueError("Informe um usuário ou e-mail válido.")
        return cleaned


class RegisterSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., min_length=5, max_length=120)
    password: str = Field(..., min_length=6, max_length=128)
    confirm_password: str = Field(..., min_length=6, max_length=128)
    role: Literal["solicitante", "tecnico"] = "solicitante"

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not USERNAME_REGEX.match(cleaned):
            raise ValueError(
                "O username deve conter apenas letras, números, ponto, hífen ou underline."
            )
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("Informe um endereço de e-mail válido.")
        return cleaned

    @model_validator(mode="after")
    def validate_passwords_match(self) -> "RegisterSchema":
        if self.password != self.confirm_password:
            raise ValueError("As senhas informadas não conferem.")
        return self