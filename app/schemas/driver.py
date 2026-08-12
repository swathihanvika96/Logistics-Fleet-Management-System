from datetime import date
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from app.models.enums import DriverStatus


class DriverCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    phone: str = Field(min_length=7, max_length=30)
    license_number: str = Field(min_length=2, max_length=100)
    license_expiry: date
    experience: float = Field(ge=0)
    status: DriverStatus = DriverStatus.ACTIVE


class DriverUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, min_length=7, max_length=30)
    license_number: str | None = Field(default=None, min_length=2, max_length=100)
    license_expiry: date | None = None
    experience: float | None = Field(default=None, ge=0)
    status: DriverStatus | None = None


class DriverResponse(DriverCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
