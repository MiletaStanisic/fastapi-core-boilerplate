# fastapi-core-boilerplate

Production-ready FastAPI starter for client/project operations.

## Included

- FastAPI with automatic OpenAPI + Swagger (`/openapi.json`, `/docs`)
- SQLAlchemy ORM with PostgreSQL-ready setup
- Redis-integrated health check
- JWT auth with role-based authorization
- Docker Compose for app + postgres + redis
- Strict lint/typecheck/test/build workflow
- Agent governance + local skills lock

## Quick start (local)

```bash
cp .env.example .env
make install
make check
uvicorn app.main:app --reload --host 0.0.0.0 --port 4400
```

## Quick start (docker)

```bash
make docker-up
```

API:

- `http://localhost:4400/docs`
- `http://localhost:4400/openapi.json`
- `http://localhost:4400/health`

## Validation workflow

```bash
python scripts/skills-verify.py
make lint
make typecheck
make test
make build
```
