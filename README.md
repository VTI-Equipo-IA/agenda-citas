# Agenda de citas

Proyecto de práctica del curso **Técnicas de desarrollo con Inteligencia Artificial**. Es la agenda de un centro de servicios en el que profesionales (kinesiología, nutrición, etc.) atienden a clientes que agendan citas. A lo largo del curso vas a ampliar este proyecto con ayuda de un agente de código, y al final lo entregas.

## Cómo obtener tu copia

1. En GitHub, presiona **Use this template** y luego **Create a new repository**. Créalo en tu cuenta y márcalo como **Private**, para que tu trabajo no quede a la vista de otras personas.
2. Clona **tu** repositorio, no este:
   ```bash
   git clone https://github.com/<tu-usuario>/<tu-repositorio>.git
   ```

## Requisitos

Python 3.12, [uv](https://docs.astral.sh/uv), Node.js 22.20 o superior, git, OpenCode 2.0 o superior y OpenSpec 1.0 o superior. El módulo 0 explica cómo instalarlos.

## Puesta en marcha

```bash
# Backend
cd backend
cp .env.example .env          # en Windows (PowerShell): copy .env.example .env
uv sync
uv run python -m app.seed     # carga datos de ejemplo
uv run uvicorn app.main:app --reload
```

La API queda en http://localhost:8000 y su documentación interactiva en http://localhost:8000/docs.

```bash
# Frontend, en otra terminal
cd frontend
npm install
npm run dev
```

La interfaz queda en http://localhost:5173.

## Verificar el entorno

Desde la raíz del repositorio:

```bash
python scripts/check_setup.py    # en macOS o Linux puede ser python3
```

El script revisa las herramientas instaladas y que las pruebas pasen, y te dice qué falta.

## Estructura

```
backend/            API (FastAPI, SQLAlchemy, SQLite)
  app/scheduling.py reglas de negocio de las citas
  tests/            pruebas (pytest)
frontend/           interfaz mínima (TypeScript, Vite)
openspec/specs/     especificaciones vigentes del sistema
.opencode/          comandos y skills de OpenSpec para OpenCode
AGENTS.md           contexto e instrucciones para el agente
scripts/            utilidades (verificación del entorno, preparación de la unidad 3.5)
```

## Qué hace hoy el sistema

- Registra profesionales, clientes y servicios (con duración y precio).
- Agenda citas, calcula la hora de término según el servicio e impide choques de horario del mismo profesional.
- Cambia el estado de una cita de agendada a completada o cancelada.

El detalle está en `openspec/specs/`. Lo que falta (búsquedas, reglas de cancelación y otras) lo irás construyendo durante el curso.

## Flujo de trabajo

- Trabaja cada actividad en una rama propia (`git switch -c nombre-de-la-rama`).
- Antes de integrar un cambio, las pruebas deben pasar (`uv run pytest`).
- Para medir la cobertura de las pruebas, ejecuta `uv run pytest --cov --cov-report=term-missing` en `backend/`.
- Al final del curso entregas este repositorio. Como es privado, invita con permiso de lectura a la cuenta de GitHub del equipo docente que se indica en la plataforma (*Settings → Collaborators*) y pega la dirección del repositorio en el formulario de entrega.
- GitHub Actions corre el linter, las pruebas y la validación de especificaciones en cada push y PR.
- En la unidad 3.5 trabajas sin especificaciones. Crea la rama desde `main` y ejecuta `python scripts/preparar_experimento_a.py`, que quita de esa rama las especificaciones y los comandos y skills de OpenSpec. La rama de la unidad 3.6 se crea desde `main` sin ese paso.
