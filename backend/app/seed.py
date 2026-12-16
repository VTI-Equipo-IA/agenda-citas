"""Carga datos de ejemplo. Uso: uv run python -m app.seed"""

from datetime import UTC, datetime, timedelta

from app.db import Base, SessionLocal, engine
from app.models import Client, Professional, Service
from app.scheduling import create_appointment


def main() -> None:
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    with SessionLocal() as session:
        kine = Professional(name="Camila Rojas", specialty="Kinesiología")
        nutri = Professional(name="Tomás Fuentes", specialty="Nutrición")
        session.add_all([kine, nutri])
        session.flush()

        sesion_kine = Service(
            name="Sesión de kinesiología", duration_minutes=45, price=25000, professional=kine
        )
        evaluacion = Service(
            name="Evaluación nutricional", duration_minutes=60, price=30000, professional=nutri
        )
        control = Service(
            name="Control nutricional", duration_minutes=30, price=18000, professional=nutri
        )
        ana = Client(name="Ana Pérez", email="ana.perez@example.com", phone="+56911111111")
        luis = Client(name="Luis Soto", email="luis.soto@example.com")
        session.add_all([sesion_kine, evaluacion, control, ana, luis])
        session.commit()

        tomorrow = (datetime.now(UTC) + timedelta(days=1)).replace(
            hour=13, minute=0, second=0, microsecond=0
        )
        create_appointment(session, ana.id, sesion_kine.id, tomorrow)
        create_appointment(session, luis.id, evaluacion.id, tomorrow)
        create_appointment(session, ana.id, control.id, tomorrow + timedelta(days=1))

    print("Datos de ejemplo cargados.")


if __name__ == "__main__":
    main()
