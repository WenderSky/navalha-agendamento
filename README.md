# Navalha & Co — Agendamento de barbearia (full-stack demo)

> ⚠️ **Aviso — código proprietário.** Este repositório é **somente para visualização** (demonstração de portfólio). **Proibido clonar, copiar, usar, modificar ou redistribuir**, no todo ou em parte, sem autorização por escrito. Todos os direitos reservados — ver [LICENSE](LICENSE).


Aplicação de agendamento online para barbearia: o cliente escolhe **serviço → barbeiro → horário**
e o sistema confirma a marcação, garantindo que não haja choque de horários.

**🔗 Demo ao vivo:** https://devanshelltech.com.br/demos/agendamento/

---

## O que esta demo demonstra

Um backend REST de verdade, em camadas, com a regra de negócio isolada e testada. O destaque
técnico é a **lógica de disponibilidade e de conflito de horários**:

- **Disponibilidade** (`GET /api/availability`): gera os slots de 30 min da janela de
  atendimento (09:00–18:00) e **remove os horários já ocupados** por agendamentos existentes
  daquele barbeiro no dia.
- **Conflito** (`POST /api/bookings`): antes de gravar, valida que o serviço e o barbeiro
  existem, que o horário está **no futuro** e que **não colide** com outro agendamento do mesmo
  barbeiro — respondendo `409` em caso de conflito e `422` para dados inválidos.

Toda essa regra mora na **camada de service** (`app/services.py`), separada das rotas e do
acesso a dados — o que a torna fácil de ler e de testar.

## Arquitetura

Separação clara de responsabilidades em camadas:

```
router  →  service  →  repository  →  banco
(HTTP)     (regra)     (acesso a dados)   (SQLite)
```

```
backend/
  app/
    main.py          # app FastAPI: metadados, tags, CORS, /docs, lifespan
    database.py      # engine SQLAlchemy + sessão por request
    models.py        # modelos ORM (preço com Decimal)
    schemas.py       # schemas Pydantic v2 (entrada/saída)
    repositories.py  # acesso a dados puro
    services.py      # regra de negócio (disponibilidade/conflito) ← destaque
    seed.py          # dados de exemplo idempotentes
    routers/
      catalog.py     # /services, /barbers
      bookings.py    # /availability, /bookings
  tests/             # pytest + TestClient
  requirements.txt
frontend/
  index.html         # interface da demo
```

- **Dinheiro** sempre com `Decimal` (`Numeric(10,2)`), nunca `float`.
- Excecões de domínio (`NotFoundError`, `ConflictError`, `ValidationError`) traduzidas em
  HTTP nos routers.
- **CORS** liberado para facilitar o consumo pelo front da demo.

## Como rodar

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# (opcional) popular o banco com dados de exemplo
.venv/bin/python -m app.seed

# subir a API (cria o schema e o seed automaticamente)
.venv/bin/uvicorn app.main:app --reload
```

Documentação interativa em **http://127.0.0.1:8000/docs**.

### Testes

```bash
cd backend
.venv/bin/python -m pytest -q
```

## Endpoints

| Método | Rota | Descrição |
| ------ | ---- | --------- |
| `GET`  | `/api/health` | Saúde da aplicação → `{"status":"ok"}` |
| `GET`  | `/api/services` | Lista os serviços |
| `GET`  | `/api/barbers` | Lista os barbeiros |
| `GET`  | `/api/availability?barber_id=&date=YYYY-MM-DD` | Horários livres do barbeiro no dia |
| `POST` | `/api/bookings` | Cria agendamento (`201`; `409` conflito; `422`/`404` inválido) |
| `GET`  | `/api/bookings` | Lista os agendamentos |

## Stack

**Python · FastAPI · SQLAlchemy · SQLite · Pydantic · pytest**

---

© 2026 Wender Fernando Azevedo Falido · Devan Shell Tech — Todos os direitos reservados.
Código proprietário, ver [LICENSE](LICENSE).
