"""Reglas de negocio de las citas.

Los routers traducen las excepciones de este módulo a respuestas HTTP. Así las reglas
se pueden probar sin pasar por la API.
"""

from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Appointment, AppointmentStatus, Client, Service


class NotFoundError(Exception):
    pass


class SchedulingConflictError(Exception):
    pass


class InvalidAppointmentError(Exception):
    pass


# Desde una cita agendada se puede pasar a completada o cancelada.
# Completada y cancelada son estados finales.
ALLOWED_TRANSITIONS: dict[AppointmentStatus, set[AppointmentStatus]] = {
    AppointmentStatus.SCHEDULED: {AppointmentStatus.COMPLETED, AppointmentStatus.CANCELLED},
    AppointmentStatus.COMPLETED: set(),
    AppointmentStatus.CANCELLED: set(),
}


def has_conflict(
    session: Session, professional_id: int, start_at: datetime, end_at: datetime
) -> bool:
    """Indica si el profesional ya tiene una cita agendada que se cruza con el intervalo."""
    overlapping = select(Appointment.id).where(
        Appointment.professional_id == professional_id,
        Appointment.status == AppointmentStatus.SCHEDULED,
        Appointment.start_at < end_at,
        Appointment.end_at > start_at,
    )
    return session.scalar(overlapping.limit(1)) is not None


def create_appointment(
    session: Session,
    client_id: int,
    service_id: int,
    start_at: datetime,
    notes: str | None = None,
    now: datetime | None = None,
) -> Appointment:
    now = now or datetime.now(UTC)
    start_at = start_at.astimezone(UTC)
    if start_at <= now:
        raise InvalidAppointmentError("La cita debe agendarse en el futuro")
    if session.get(Client, client_id) is None:
        raise NotFoundError("Cliente no encontrado")
    service = session.get(Service, service_id)
    if service is None:
        raise NotFoundError("Servicio no encontrado")

    end_at = start_at + timedelta(minutes=service.duration_minutes)
    if has_conflict(session, service.professional_id, start_at, end_at):
        raise SchedulingConflictError("El profesional ya tiene una cita en ese horario")

    appointment = Appointment(
        client_id=client_id,
        service_id=service_id,
        professional_id=service.professional_id,
        start_at=start_at,
        end_at=end_at,
        notes=notes,
    )
    session.add(appointment)
    session.commit()
    return appointment


def change_status(
    session: Session, appointment_id: int, new_status: AppointmentStatus
) -> Appointment:
    appointment = session.get(Appointment, appointment_id)
    if appointment is None:
        raise NotFoundError("Cita no encontrada")
    if new_status not in ALLOWED_TRANSITIONS[appointment.status]:
        raise InvalidAppointmentError(
            f"No se puede pasar de '{appointment.status}' a '{new_status}'"
        )
    appointment.status = new_status
    session.commit()
    return appointment
