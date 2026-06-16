"""Configuracao do banco (SQLAlchemy 2.x + SQLite).

Centraliza o engine, a fabrica de sessoes e a Base declarativa.
A dependencia ``get_db`` entrega uma sessao por request e garante o fechamento.
"""
from __future__ import annotations

import os
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# Caminho do banco fica ao lado do pacote app/ (backend/app.db).
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'app.db')}")

# check_same_thread=False: necessario porque o SQLite e usado em multiplas threads do servidor.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Base declarativa para todos os modelos ORM."""


def get_db() -> Iterator[Session]:
    """Dependencia FastAPI: abre uma sessao por request e fecha ao final."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
