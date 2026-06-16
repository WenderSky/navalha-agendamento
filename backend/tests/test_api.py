"""Testes de integracao da API (pytest + TestClient)."""
from __future__ import annotations

from datetime import datetime, timedelta

from fastapi.testclient import TestClient


def _amanha() -> datetime:
    """Um horario garantidamente no futuro, alinhado a um slot (09:00)."""
    d = (datetime.utcnow() + timedelta(days=1)).date()
    return datetime(d.year, d.month, d.day, 9, 0)


def test_health(client: TestClient) -> None:
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_listar_servicos(client: TestClient) -> None:
    resp = client.get("/api/services")
    assert resp.status_code == 200
    dados = resp.json()
    assert len(dados) == 3
    assert dados[0]["nome"] == "Corte masculino"
    # Dinheiro serializado como string decimal (Decimal -> "45.00").
    assert dados[0]["preco"] == "45.00"


def test_listar_barbeiros(client: TestClient) -> None:
    resp = client.get("/api/barbers")
    assert resp.status_code == 200
    dados = resp.json()
    assert len(dados) == 2
    assert {b["nome"] for b in dados} == {"Rafael", "Bruno"}


def test_availability_retorna_slots(client: TestClient) -> None:
    dia = _amanha().date().isoformat()
    resp = client.get(f"/api/availability?barber_id=1&date={dia}")
    assert resp.status_code == 200
    body = resp.json()
    # 09:00-18:00 em slots de 30 min => 18 slots, indo de 09:00 a 17:30.
    assert len(body["slots"]) == 18
    assert body["slots"][0] == "09:00"
    assert body["slots"][-1] == "17:30"


def test_availability_remove_ocupados(client: TestClient) -> None:
    inicio = _amanha()
    dia = inicio.date().isoformat()

    # Antes: 09:00 esta livre.
    antes = client.get(f"/api/availability?barber_id=1&date={dia}").json()["slots"]
    assert "09:00" in antes

    # Cria um booking as 09:00.
    resp = client.post(
        "/api/bookings",
        json={
            "service_id": 1,
            "barber_id": 1,
            "cliente_nome": "Joao",
            "telefone": "11999999999",
            "inicio": inicio.isoformat(),
        },
    )
    assert resp.status_code == 201

    # Depois: 09:00 sumiu da disponibilidade.
    depois = client.get(f"/api/availability?barber_id=1&date={dia}").json()["slots"]
    assert "09:00" not in depois
    assert len(depois) == len(antes) - 1


def test_criar_booking_valido(client: TestClient) -> None:
    inicio = _amanha()
    resp = client.post(
        "/api/bookings",
        json={
            "service_id": 1,
            "barber_id": 1,
            "cliente_nome": "Maria",
            "telefone": "11988887777",
            "inicio": inicio.isoformat(),
        },
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] > 0
    assert body["cliente_nome"] == "Maria"

    # Aparece na listagem.
    lista = client.get("/api/bookings").json()
    assert any(b["id"] == body["id"] for b in lista)


def test_booking_conflitante_409(client: TestClient) -> None:
    inicio = _amanha()
    payload = {
        "service_id": 1,
        "barber_id": 1,
        "cliente_nome": "Cliente A",
        "telefone": "11900000000",
        "inicio": inicio.isoformat(),
    }
    assert client.post("/api/bookings", json=payload).status_code == 201

    # Mesmo barbeiro, mesmo horario => conflito.
    payload["cliente_nome"] = "Cliente B"
    conflito = client.post("/api/bookings", json=payload)
    assert conflito.status_code == 409


def test_booking_no_passado_422(client: TestClient) -> None:
    passado = (datetime.utcnow() - timedelta(days=1)).replace(microsecond=0)
    resp = client.post(
        "/api/bookings",
        json={
            "service_id": 1,
            "barber_id": 1,
            "cliente_nome": "Atrasado",
            "telefone": "11900000000",
            "inicio": passado.isoformat(),
        },
    )
    assert resp.status_code == 422


def test_booking_servico_inexistente_422(client: TestClient) -> None:
    resp = client.post(
        "/api/bookings",
        json={
            "service_id": 999,
            "barber_id": 1,
            "cliente_nome": "Fulano",
            "telefone": "11900000000",
            "inicio": _amanha().isoformat(),
        },
    )
    assert resp.status_code == 422


def test_booking_barbeiro_inexistente_404(client: TestClient) -> None:
    resp = client.post(
        "/api/bookings",
        json={
            "service_id": 1,
            "barber_id": 999,
            "cliente_nome": "Fulano",
            "telefone": "11900000000",
            "inicio": _amanha().isoformat(),
        },
    )
    assert resp.status_code == 404


def test_payload_invalido_422(client: TestClient) -> None:
    # cliente_nome vazio viola o schema Pydantic.
    resp = client.post(
        "/api/bookings",
        json={
            "service_id": 1,
            "barber_id": 1,
            "cliente_nome": "",
            "telefone": "11900000000",
            "inicio": _amanha().isoformat(),
        },
    )
    assert resp.status_code == 422
