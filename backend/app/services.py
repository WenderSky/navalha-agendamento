"""Camada de service: regras de negocio.

Aqui mora o destaque tecnico do projeto: o calculo de disponibilidade
(slots de 30 min, 09:00-18:00) e a deteccao de conflito de horario.

Excecoes de dominio sao traduzidas para HTTP nos routers.
"""
from __future__ import annotations

from datetime import date, datetime, time, timedelta

from sqlalchemy.orm import Session

from .models import Booking
from .repositories import BarberRepository, BookingRepository, ServiceRepository
from .schemas import BookingCreate

# Janela de atendimento e granularidade dos slots.
HORA_ABERTURA = time(9, 0)
HORA_FECHAMENTO = time(18, 0)
SLOT_MIN = 30


class DomainError(Exception):
    """Erro de regra de negocio com codigo HTTP associado."""

    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class NotFoundError(DomainError):
    def __init__(self, detail: str) -> None:
        super().__init__(404, detail)


class ConflictError(DomainError):
    def __init__(self, detail: str) -> None:
        super().__init__(409, detail)


class ValidationError(DomainError):
    def __init__(self, detail: str) -> None:
        super().__init__(422, detail)


def _gerar_slots_do_dia(dia: date) -> list[datetime]:
    """Todos os horarios possiveis do dia, de 30 em 30 min, dentro da janela.

    O ultimo slot e o que ainda comeca antes (ou em) HORA_FECHAMENTO ja
    descontada a duracao de um slot — ou seja, nao geramos um slot as 18:00.
    """
    slots: list[datetime] = []
    atual = datetime.combine(dia, HORA_ABERTURA)
    limite = datetime.combine(dia, HORA_FECHAMENTO)
    while atual + timedelta(minutes=SLOT_MIN) <= limite:
        slots.append(atual)
        atual += timedelta(minutes=SLOT_MIN)
    return slots


class CatalogService:
    """Leitura do catalogo (servicos e barbeiros)."""

    def __init__(self, db: Session) -> None:
        self.services = ServiceRepository(db)
        self.barbers = BarberRepository(db)

    def listar_servicos(self):
        return self.services.list()

    def listar_barbeiros(self):
        return self.barbers.list()


class BookingService:
    """Disponibilidade e criacao de agendamentos."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.services = ServiceRepository(db)
        self.barbers = BarberRepository(db)
        self.bookings = BookingRepository(db)

    def disponibilidade(self, barber_id: int, dia: date) -> list[str]:
        """Retorna os horarios livres (HH:MM) de um barbeiro num dia.

        Estrategia: gera todos os slots da janela e remove os que ja tem
        booking. A comparacao e por horario de inicio exato do slot.
        """
        if self.barbers.get(barber_id) is None:
            raise NotFoundError("Barbeiro nao encontrado.")

        inicio_dia = datetime.combine(dia, time.min)
        fim_dia = inicio_dia + timedelta(days=1)
        ocupados = {
            b.inicio
            for b in self.bookings.list_for_barber_between(barber_id, inicio_dia, fim_dia)
        }

        livres = [s for s in _gerar_slots_do_dia(dia) if s not in ocupados]
        return [s.strftime("%H:%M") for s in livres]

    def criar(self, dados: BookingCreate) -> Booking:
        """Cria um agendamento validando existencia, futuro e conflito.

        Ordem das validacoes:
        1. servico e barbeiro precisam existir (404 / 422);
        2. horario precisa estar no futuro (422);
        3. nao pode haver outro booking do mesmo barbeiro no mesmo horario (409).
        """
        if self.services.get(dados.service_id) is None:
            raise ValidationError("Servico nao encontrado.")
        if self.barbers.get(dados.barber_id) is None:
            raise NotFoundError("Barbeiro nao encontrado.")

        # Normaliza para comparacao no fuso "naive" usado no banco.
        inicio = dados.inicio.replace(tzinfo=None) if dados.inicio.tzinfo else dados.inicio
        if inicio <= datetime.utcnow():
            raise ValidationError("O horario do agendamento precisa estar no futuro.")

        if self.bookings.exists_at(dados.barber_id, inicio):
            raise ConflictError("Ja existe um agendamento para esse barbeiro nesse horario.")

        booking = Booking(
            service_id=dados.service_id,
            barber_id=dados.barber_id,
            cliente_nome=dados.cliente_nome,
            telefone=dados.telefone,
            inicio=inicio,
        )
        return self.bookings.add(booking)

    def listar(self) -> list[Booking]:
        return self.bookings.list()
