from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models.enums import UserRole
from app.models.fuel import Fuel
from app.models.trip import Trip
from app.models.user import User
from app.models.vehicle import Vehicle
from app.schemas.fuel import FuelCreate, FuelResponse

router = APIRouter(prefix="/fuel", tags=["Fuel"])


@router.post("", response_model=FuelResponse, status_code=201)
def create_fuel(
    data: FuelCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER, UserRole.DRIVER)),
):
    if not db.get(Vehicle, data.vehicle_id):
        raise HTTPException(404, "Vehicle not found")

    if data.trip_id and not db.get(Trip, data.trip_id):
        raise HTTPException(404, "Trip not found")

    fuel = Fuel(
        **data.model_dump(),
        total_cost=round(data.quantity * data.price_per_litre, 2),
    )
    db.add(fuel)
    db.commit()
    db.refresh(fuel)
    return fuel


@router.get("", response_model=list[FuelResponse])
def list_fuel(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Fuel).order_by(Fuel.fuel_date.desc()).all()


@router.get("/vehicle/{vehicle_id}/fuel-history", response_model=list[FuelResponse])
def vehicle_fuel_history(
    vehicle_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    if not db.get(Vehicle, vehicle_id):
        raise HTTPException(404, "Vehicle not found")
    return db.query(Fuel).filter(Fuel.vehicle_id == vehicle_id).order_by(Fuel.fuel_date.desc()).all()
