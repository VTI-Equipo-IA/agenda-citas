from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.db import SessionDep
from app.models import Professional
from app.schemas import ProfessionalCreate, ProfessionalRead

router = APIRouter(prefix="/professionals", tags=["professionals"])


@router.post("", response_model=ProfessionalRead, status_code=status.HTTP_201_CREATED)
def create_professional(data: ProfessionalCreate, session: SessionDep):
    professional = Professional(**data.model_dump())
    session.add(professional)
    session.commit()
    return professional


@router.get("", response_model=list[ProfessionalRead])
def list_professionals(session: SessionDep):
    return session.scalars(select(Professional).order_by(Professional.name)).all()


@router.get("/{professional_id}", response_model=ProfessionalRead)
def get_professional(professional_id: int, session: SessionDep):
    professional = session.get(Professional, professional_id)
    if professional is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Profesional no encontrado")
    return professional
