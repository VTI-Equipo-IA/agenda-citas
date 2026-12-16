from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app import scheduling
from app.db import SessionDep
from app.models import Appointment
from app.schemas import AppointmentCreate, AppointmentRead, AppointmentStatusUpdate

router = APIRouter(prefix="/appointments", tags=["appointments"])


def _to_http(error: Exception) -> HTTPException:
    if isinstance(error, scheduling.NotFoundError):
        return HTTPException(status.HTTP_404_NOT_FOUND, str(error))
    if isinstance(error, scheduling.SchedulingConflictError):
        return HTTPException(status.HTTP_409_CONFLICT, str(error))
    return HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error))


DOMAIN_ERRORS = (
    scheduling.NotFoundError,
    scheduling.SchedulingConflictError,
    scheduling.InvalidAppointmentError,
)


@router.post("", response_model=AppointmentRead, status_code=status.HTTP_201_CREATED)
def create_appointment(data: AppointmentCreate, session: SessionDep):
    try:
        return scheduling.create_appointment(session, **data.model_dump())
    except DOMAIN_ERRORS as error:
        raise _to_http(error) from error


@router.get("", response_model=list[AppointmentRead])
def list_appointments(session: SessionDep):
    return session.scalars(select(Appointment).order_by(Appointment.start_at)).all()


@router.get("/{appointment_id}", response_model=AppointmentRead)
def get_appointment(appointment_id: int, session: SessionDep):
    appointment = session.get(Appointment, appointment_id)
    if appointment is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Cita no encontrada")
    return appointment


@router.patch("/{appointment_id}/status", response_model=AppointmentRead)
def update_status(appointment_id: int, data: AppointmentStatusUpdate, session: SessionDep):
    try:
        return scheduling.change_status(session, appointment_id, data.status)
    except DOMAIN_ERRORS as error:
        raise _to_http(error) from error
