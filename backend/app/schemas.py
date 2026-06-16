"""Schemas Pydantic v2 (entrada e saida da API)."""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ServiceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    duracao_min: int
    preco: Decimal


class BarberOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    ativo: bool


class AvailabilityOut(BaseModel):
    """Lista de horarios livres (HH:MM) de um barbeiro em um dia."""

    barber_id: int
    date: str
    slots: list[str]


class BookingCreate(BaseModel):
    service_id: int
    barber_id: int
    cliente_nome: str = Field(min_length=1, max_length=120)
    telefone: str = Field(min_length=1, max_length=40)
    inicio: datetime


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    service_id: int
    barber_id: int
    cliente_nome: str
    telefone: str
    inicio: datetime
    criado_em: datetime
