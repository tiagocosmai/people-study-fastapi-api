# people-study-fastapi-api

API **People** em **FastAPI** espelhando o contrato de **people-api** (NestJS) e **people-study-springboot-api** (Spring Boot): mesmos caminhos REST, papéis JWT, seed e coleções MongoDB `users` e `people`.

Repositório: [tiagocosmai/people-study-fastapi-api](https://github.com/tiagocosmai/people-study-fastapi-api).

## Stack

- Python **3.12**, FastAPI, Uvicorn
- MongoDB (Motor) — mesma `DATABASE_URL` que o Nest/Spring, incluindo **`replicaSet=rs0`** com o `docker-compose` deste repositório
- JWT (access + refresh, `expiresIn` **3600**), segredos derivados com **SHA-256** (igual ao Spring Boot), BCrypt **10**
- OpenAPI / Swagger UI em `/docs`; redirecionamentos `/api-docs` e `/swagger` como no Spring

## Pré-requisitos

- Python **3.12+**
- MongoDB acessível (ou `make docker-up`)

## Configuração

```bash
cp .env.example .env
# Ajusta DATABASE_URL, JWT_SECRET, JWT_REFRESH_SECRET, PORT
```

Se o teu `pip` aponta para um índice privado sem estes pacotes, instala com PyPI público:

```bash
pip install -r requirements.txt -i https://pypi.org/simple
```

## Correr

```bash
make install
make run
```

Por defeito: **http://localhost:3000**

- Health: `GET /health`, `GET /health-check`
- Swagger UI: **http://localhost:3000/docs** (ou `/api-docs` → redireciona)

## Docker (Mongo + API)

```bash
make docker-up
```

## Utilizadores seed (idempotente)

| Utilizador | Password   | Role   |
|------------|------------|--------|
| admin      | Admin@123  | ADMIN  |
| system     | Admin@123  | SYSTEM |
| viewer     | Admin@123  | VIEWER |

## Endpoints (resumo)

| Método | Caminho | Auth / roles |
|--------|---------|----------------|
| POST | `/api/user/login` | Público |
| POST | `/api/user/refresh` | Público |
| POST | `/api/user/forgot-password` | Público |
| POST | `/api/user` | ADMIN |
| GET | `/api/user?search=` | ADMIN, SYSTEM |
| GET | `/api/user/{id}` | ADMIN, SYSTEM |
| PUT | `/api/user/{id}` | ADMIN |
| DELETE | `/api/user/{id}` | ADMIN |
| POST | `/api/people` | ADMIN, SYSTEM |
| GET | `/api/people?search=` | ADMIN, SYSTEM, VIEWER |
| GET | `/api/people/{id}` | ADMIN, SYSTEM, VIEWER |
| PUT | `/api/people/{id}` | ADMIN, SYSTEM |
| DELETE | `/api/people/{id}` | ADMIN, SYSTEM |

Header: `Authorization: Bearer <accessToken>`.

**Nota:** tokens não são intercambiáveis com o **Nest** (`people-api`) se usares o mesmo texto em `JWT_SECRET`; o alinhamento é com o **Spring** (derivação SHA-256) e com o modelo de dados.

## Licença

MIT
