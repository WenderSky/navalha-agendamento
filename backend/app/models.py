"""Modelos ORM (SQLAlchemy 2.x, mapped_column tipado).

Dinheiro (preco) usa Numeric/Decimal para evitar erros de ponto flutuante.
"""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Service(Base):
    """Servico oferecido (corte, barba, etc.)."""

    __tablename__ = "services"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    duracao_min: Mapped[int] = mapped_column(nullable=False)
    # Numeric mapeia para Decimal no Python; precisao adequada para dinheiro.
    preco: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)


class Barber(Base):
    """Barbeiro da equipe."""

    __tablename__ = "barbers"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Booking(Base):
    """Agendamento de um cliente com um barbeiro para um servico."""

    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True)
    service_id: Mapped[int] = mapped_column(ForeignKey("services.id"), nullable=False)
    barber_id: Mapped[int] = mapped_column(ForeignKey("barbers.id"), nullable=False)
    cliente_nome: Mapped[str] = mapped_column(String(120), nullable=False)
    telefone: Mapped[str] = mapped_column(String(40), nullable=False)
    inicio: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    service: Mapped[Service] = relationship()
    barber: Mapped[Barber] = relationship()
