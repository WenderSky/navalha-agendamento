"""Rotas de catalogo: servicos e barbeiros."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import BarberOut, ServiceOut
from ..services import CatalogService

router = APIRouter(prefix="/api", tags=["catalogo"])


@router.get("/services", response_model=list[ServiceOut])
def listar_servicos(db: Session = Depends(get_db)) -> list[ServiceOut]:
    return CatalogService(db).listar_servicos()


@router.get("/barbers", response_model=list[BarberOut])
def listar_barbeiros(db: Session = Depends(get_db)) -> list[BarberOut]:
    return CatalogService(db).listar_barbeiros()
