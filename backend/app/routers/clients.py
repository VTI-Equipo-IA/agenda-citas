from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.db import SessionDep
from app.models import Client
from app.schemas import ClientCreate, ClientRead

router = APIRouter(prefix="/clients", tags=["clients"])


@router.post("", response_model=ClientRead, status_code=status.HTTP_201_CREATED)
def create_client(data: ClientCreate, session: SessionDep):
    email = data.email.lower()
    if session.scalar(select(Client).where(Client.email == email)) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Ya existe un cliente con ese correo")
    client = Client(**data.model_dump(exclude={"email"}), email=email)
    session.add(client)
    session.commit()
    return client


@router.get("", response_model=list[ClientRead])
def list_clients(session: SessionDep):
    return session.scalars(select(Client).order_by(Client.name)).all()


@router.get("/{client_id}", response_model=ClientRead)
def get_client(client_id: int, session: SessionDep):
    client = session.get(Client, client_id)
    if client is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Cliente no encontrado")
    return client
