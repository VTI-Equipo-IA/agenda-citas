from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.db import SessionDep
from app.models import Professional, Service
from app.schemas import ServiceCreate, ServiceRead

router = APIRouter(prefix="/services", tags=["services"])


@router.post("", response_model=ServiceRead, status_code=status.HTTP_201_CREATED)
def create_service(data: ServiceCreate, session: SessionDep):
    if session.get(Professional, data.professional_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Profesional no encontrado")
    service = Service(**data.model_dump())
    session.add(service)
    session.commit()
    return service


@router.get("", response_model=list[ServiceRead])
def list_services(session: SessionDep):
    return session.scalars(select(Service).order_by(Service.name)).all()


@router.get("/{service_id}", response_model=ServiceRead)
def get_service(service_id: int, session: SessionDep):
    service = session.get(Service, service_id)
    if service is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Servicio no encontrado")
    return service
