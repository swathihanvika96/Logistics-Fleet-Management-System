from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from app.models.enums import TripStatus


class TrackingCreate(BaseModel):
    location: str = Field(min_length=1, max_length=255)
    status: TripStatus
    remarks: str | None = Field(default=None, max_length=500)


class TrackingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    trip_id: int
    location: str
    status: TripStatus
    remarks: str | None
    timestamp: datetime