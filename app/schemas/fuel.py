from datetime import date
from pydantic import BaseModel, ConfigDict, Field


class FuelCreate(BaseModel):
    vehicle_id: int
    trip_id: int | None = None
    fuel_type: str = Field(min_length=2, max_length=50)
    quantity: float = Field(gt=0)
    price_per_litre: float = Field(gt=0)
    fuel_date: date


class FuelResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vehicle_id: int
    trip_id: int | None
    fuel_type: str
    quantity: float
    price_per_litre: float
    total_cost: float
    fuel_date: date