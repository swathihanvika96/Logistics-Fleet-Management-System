from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models.enums import TripStatus, UserRole
from app.models.trip import Trip
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.trip import TripCreate, TripResponse
from app.services.trip_service import create_trip, update_trip_status

router = APIRouter(prefix="/trips", tags=["Trips"])


@router.post("", response_model=TripResponse, status_code=201)
def create(
    data: TripCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER)),
):
    return create_trip(db, data, current_user.id)


@router.get("", response_model=PaginatedResponse)
def list_trips(
    trip_status: TripStatus | None = None,
    source: str | None = None,
    destination: str | None = None,
    trip_date: date | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(Trip)
    if trip_status:
        query = query.filter(Trip.trip_status == trip_status.value)
    if source:
        query = query.filter(Trip.source.ilike(f"%{source}%"))
    if destination:
        query = query.filter(Trip.destination.ilike(f"%{destination}%"))
    if trip_date:
        query = query.filter(Trip.start_date == trip_date)

    total = query.count()
    data = query.offset((page - 1) * limit).limit(limit).all()
    return {"total_records": total, "current_page": page, "limit": limit, "data": data}


@router.get("/{trip_id}", response_model=TripResponse)
def get_trip(trip_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    trip = db.get(Trip, trip_id)
    if not trip:
        raise HTTPException(404, "Trip not found")
    return trip


@router.put("/{trip_id}/start", response_model=TripResponse)
def start_trip(trip_id: int, db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER, UserRole.DRIVER))):
    trip = db.get(Trip, trip_id)
    if not trip:
        raise HTTPException(404, "Trip not found")
    return update_trip_status(db, trip, TripStatus.STARTED)


@router.put("/{trip_id}/complete", response_model=TripResponse)
def complete_trip(trip_id: int, db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER, UserRole.DRIVER))):
    trip = db.get(Trip, trip_id)
    if not trip:
        raise HTTPException(404, "Trip not found")
    return update_trip_status(db, trip, TripStatus.DELIVERED)


@router.put("/{trip_id}/cancel", response_model=TripResponse)
def cancel_trip(trip_id: int, db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER))):
    trip = db.get(Trip, trip_id)
    if not trip:
        raise HTTPException(404, "Trip not found")
    return update_trip_status(db, trip, TripStatus.CANCELLED)
