from datetime import date
from pydantic import BaseModel, ConfigDict, Field
from app.models.enums import MaintenanceStatus


class MaintenanceCreate(BaseModel):
    vehicle_id: int
    service_type: str = Field(min_length=2, max_length=100)
    service_date: date
    service_cost: float = Field(gt=0)
    current_km: float = Field(ge=0)
    description: str | None = Field(default=None, max_length=500)
    status: MaintenanceStatus = MaintenanceStatus.SCHEDULED


class MaintenanceUpdate(BaseModel):
    service_type: str | None = None
    service_date: date | None = None
    service_cost: float | None = Field(default=None, gt=0)
    current_km: float | None = Field(default=None, ge=0)
    description: str | None = None
    status: MaintenanceStatus | None = None


class MaintenanceResponse(MaintenanceCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
