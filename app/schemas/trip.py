from datetime import date
from pydantic import BaseModel, ConfigDict, Field
from app.models.enums import TripStatus


class TripCreate(BaseModel):
    vehicle_id: int
    driver_id: int
    source: str = Field(min_length=1, max_length=150)
    destination: str = Field(min_length=1, max_length=150)
    start_date: date
    expected_delivery_date: date
    distance: float = Field(gt=0)


class TripResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vehicle_id: int
    driver_id: int
    source: str
    destination: str
    start_date: date
    expected_delivery_date: date
    distance: float
    trip_status: TripStatus
