from datetime import datetime

from pydantic import AwareDatetime, BaseModel, ConfigDict, EmailStr, Field

from app.models import AppointmentStatus


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ProfessionalCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    specialty: str = Field(min_length=1, max_length=120)


class ProfessionalRead(ORMModel, ProfessionalCreate):
    id: int


class ClientCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=30)


class ClientRead(ORMModel, ClientCreate):
    id: int


class ServiceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    duration_minutes: int = Field(gt=0, le=480)
    price: int = Field(ge=0)
    professional_id: int


class ServiceRead(ORMModel, ServiceCreate):
    id: int


class AppointmentCreate(BaseModel):
    client_id: int
    service_id: int
    start_at: AwareDatetime
    notes: str | None = Field(default=None, max_length=500)


class AppointmentRead(ORMModel):
    id: int
    client_id: int
    service_id: int
    professional_id: int
    start_at: datetime
    end_at: datetime
    status: AppointmentStatus
    notes: str | None


class AppointmentStatusUpdate(BaseModel):
    status: AppointmentStatus
