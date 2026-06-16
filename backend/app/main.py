"""Ponto de entrada da API — Navalha & Co.

Cria a aplicacao FastAPI com metadados/tags, libera CORS, registra os routers
e garante a criacao das tabelas na inicializacao.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routers import bookings, catalog
from .seed import seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Garante o schema e os dados de exemplo ao subir o servidor."""
    Base.metadata.create_all(bind=engine)
    seed()
    yield


tags_metadata = [
    {"name": "catalogo", "description": "Servicos oferecidos e equipe de barbeiros."},
    {"name": "agendamentos", "description": "Disponibilidade e marcacao de horarios."},
    {"name": "infra", "description": "Saude da aplicacao."},
]

app = FastAPI(
    title="Navalha & Co — API de Agendamento",
    description="Backend de agendamento online para a barbearia Navalha & Co.",
    version="1.0.0",
    openapi_tags=tags_metadata,
    lifespan=lifespan,
)

# CORS liberado (demo de portfolio; em producao restringir as origens).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(catalog.router)
app.include_router(bookings.router)


@app.get("/api/health", tags=["infra"])
def health() -> dict[str, str]:
    return {"status": "ok"}
