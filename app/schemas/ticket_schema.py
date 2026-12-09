from typing import Literal

from pydantic import BaseModel, Field, field_validator


class TicketCreateSchema(BaseModel):
    title: str = Field(..., min_length=3, max_length=150)
    description: str = Field(..., min_length=5, max_length=2000)
    priority: Literal["baixa", "media", "alta"] = "media"

    @field_validator("title", "description")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Este campo não pode ficar vazio.")
        return cleaned


class TicketUpdateSchema(BaseModel):
    status: Literal["aberto", "em_andamento", "concluido"]
    resolution_notes: str | None = Field(default=None, max_length=2000)

    @field_validator("resolution_notes")
    @classmethod
    def normalize_notes(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None