"""Popula o banco com dados de exemplo (idempotente).

Roda direto: ``python -m app.seed`` (a partir de backend/).
Nao duplica: so insere se a tabela correspondente estiver vazia.
"""
from __future__ import annotations

from decimal import Decimal

from .database import Base, SessionLocal, engine
from .models import Barber, Service

SERVICOS = [
    {"nome": "Corte masculino", "duracao_min": 30, "preco": Decimal("45.00")},
    {"nome": "Barba", "duracao_min": 30, "preco": Decimal("35.00")},
    {"nome": "Corte + Barba", "duracao_min": 60, "preco": Decimal("70.00")},
    {"nome": "Acabamento (pezinho)", "duracao_min": 30, "preco": Decimal("20.00")},
    {"nome": "Sobrancelha", "duracao_min": 30, "preco": Decimal("15.00")},
]

BARBEIROS = [
    {"nome": "Rafael", "ativo": True},
    {"nome": "Bruno", "ativo": True},
    {"nome": "Diego", "ativo": True},
]


def seed() -> None:
    """Cria as tabelas e insere os dados de exemplo, se ainda nao existirem."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Service).count() == 0:
            db.add_all(Service(**s) for s in SERVICOS)
        if db.query(Barber).count() == 0:
            db.add_all(Barber(**b) for b in BARBEIROS)
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
    print("Seed concluido.")
