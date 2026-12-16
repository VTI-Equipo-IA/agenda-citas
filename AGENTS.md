# AGENTS.md

Agenda de citas para un centro de servicios. Hay profesionales que prestan servicios y clientes que agendan citas.

## Stack
- `backend/` tiene la API en Python 3.12 con FastAPI, SQLAlchemy 2 y SQLite, gestionada con uv.
- `frontend/` tiene una interfaz mínima en TypeScript con Vite, sin framework.
- `openspec/specs/` contiene las especificaciones vigentes. Son la fuente de verdad del comportamiento.

## Comandos
- Pruebas: `cd backend && uv run pytest`
- Cobertura: `cd backend && uv run pytest --cov --cov-report=term-missing`
- Linter y formato: `cd backend && uv run ruff check . && uv run ruff format .`
- API local: `cd backend && uv run uvicorn app.main:app --reload`
- Frontend: `cd frontend && npm run dev` y `npm run typecheck`
- Especificaciones: `openspec validate --all`

## Convenciones
- El código (nombres, endpoints) va en inglés. Comentarios, mensajes de error y documentación van en español.
- Las reglas de negocio de las citas viven en `backend/app/scheduling.py`. Los routers solo traducen a HTTP.
- Las fechas llegan con zona horaria y se guardan en UTC. Los montos son enteros en pesos chilenos.
- Todo cambio de comportamiento lleva pruebas en `backend/tests/` y deja la suite en verde.

## Restricciones
- No leas ni modifiques `backend/.env`. Usa `backend/.env.example` como referencia.
- No agregues dependencias sin justificarlo en la propuesta o en el PR.
- No cambies comportamiento que no esté en la especificación o en la tarea pedida.
