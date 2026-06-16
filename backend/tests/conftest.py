"""Fixtures de teste: banco SQLite em memoria isolado + TestClient.

Cada teste recebe um banco limpo, com schema criado e dados de exemplo
inseridos, sem tocar no app.db real.
"""
from __future__ import annotations

from decimal import Decimal
from typing import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import main
from app.database import Base, get_db
from app.models import Barber, Service


@pytest.fixture()
def client() -> Iterator[TestClient]:
    # Banco em memoria; StaticPool mantem a mesma conexao entre threads.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    # Popula dados de exemplo deterministicos.
    db = TestingSession()
    db.add_all(
        [
            Service(nome="Corte masculino", duracao_min=30, preco=Decimal("45.00")),
            Service(nome="Barba", duracao_min=30, preco=Decimal("35.00")),
            Service(nome="Corte + Barba", duracao_min=60, preco=Decimal("70.00")),
        ]
    )
    db.add_all(
        [
            Barber(nome="Rafael", ativo=True),
            Barber(nome="Bruno", ativo=True),
        ]
    )
    db.commit()
    db.close()

    def override_get_db():
        session = TestingSession()
        try:
            yield session
        finally:
            session.close()

    # Sobrescreve a dependencia para usar o banco em memoria do teste.
    main.app.dependency_overrides[get_db] = override_get_db

    # Sem 'with': nao dispara o lifespan (que criaria/semearia o app.db real).
    test_client = TestClient(main.app)
    try:
        yield test_client
    finally:
        main.app.dependency_overrides.clear()
