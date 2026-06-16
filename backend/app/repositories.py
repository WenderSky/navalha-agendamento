"""Camada de repositorio: acesso a dados puro (sem regra de negocio).

Recebe sempre uma Session ja aberta; nao faz commit (isso e responsabilidade
da camada de service, que controla a transacao).
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Barber, Booking, Service


class ServiceRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self) -> list[Service]:
        return list(self.db.scalars(select(Service).order_by(Service.id)))

    def get(self, service_id: int) -> Service | None:
        return self.db.get(Service, service_id)


class BarberRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self) -> list[Barber]:
        return list(self.db.scalars(select(Barber).order_by(Barber.id)))

    def get(self, barber_id: int) -> Barber | None:
        return self.db.get(Barber, barber_id)


class BookingRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self) -> list[Booking]:
        return list(self.db.scalars(select(Booking).order_by(Booking.inicio)))

    def list_for_barber_between(
        self, barber_id: int, inicio: datetime, fim: datetime
    ) -> list[Booking]:
        """Bookings de um barbeiro com inicio dentro do intervalo [inicio, fim)."""
        stmt = (
            select(Booking)
            .where(Booking.barber_id == barber_id)
            .where(Booking.inicio >= inicio)
            .where(Booking.inicio < fim)
            .order_by(Booking.inicio)
        )
        return list(self.db.scalars(stmt))

    def exists_at(self, barber_id: int, inicio: datetime) -> bool:
        """True se ja existe booking do barbeiro exatamente nesse horario."""
        stmt = (
            select(Booking.id)
            .where(Booking.barber_id == barber_id)
            .where(Booking.inicio == inicio)
        )
        return self.db.scalar(stmt) is not None

    def add(self, booking: Booking) -> Booking:
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        return booking
