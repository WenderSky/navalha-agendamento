"""Rotas de disponibilidade e agendamentos.

Os routers sao finos: delegam a regra ao BookingService e traduzem
as excecoes de dominio (DomainError) para HTTPException.
"""
from __future__ import annotations

from datetime import date as date_type

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import AvailabilityOut, BookingCreate, BookingOut
from ..services import BookingService, DomainError

router = APIRouter(prefix="/api", tags=["agendamentos"])


@router.get("/availability", response_model=AvailabilityOut)
def disponibilidade(
    barber_id: int = Query(..., description="ID do barbeiro"),
    date: date_type = Query(..., description="Dia no formato YYYY-MM-DD"),
    db: Session = Depends(get_db),
) -> AvailabilityOut:
    service = BookingService(db)
    try:
        slots = service.disponibilidade(barber_id, date)
    except DomainError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    return AvailabilityOut(barber_id=barber_id, date=date.isoformat(), slots=slots)


@router.post("/bookings", response_model=BookingOut, status_code=201)
def criar_agendamento(
    payload: BookingCreate, db: Session = Depends(get_db)
) -> BookingOut:
    service = BookingService(db)
    try:
        return service.criar(payload)
    except DomainError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.get("/bookings", response_model=list[BookingOut])
def listar_agendamentos(db: Session = Depends(get_db)) -> list[BookingOut]:
    return BookingService(db).listar()
