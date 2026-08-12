from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.enums import TripStatus
from app.models.tracking import Tracking
from app.models.trip import Trip
from app.models.user import User
from app.schemas.tracking import TrackingCreate, TrackingResponse
from app.services.trip_service import update_trip_status

router = APIRouter(prefix="/trips", tags=["Delivery Tracking"])


@router.post("/{trip_id}/tracking", response_model=TrackingResponse, status_code=201)
def add_tracking(
    trip_id: int,
    data: TrackingCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    trip = db.get(Trip, trip_id)
    if not trip:
        raise HTTPException(404, "Trip not found")

    if trip.trip_status == TripStatus.DELIVERED.value:
        raise HTTPException(400, "Completed trips cannot receive tracking updates")

    if trip.trip_status == TripStatus.CANCELLED.value:
        raise HTTPException(400, "Cancelled trips cannot receive tracking updates")

    # If the tracking status is a major status, use the same business rules
    # as the dedicated start/complete/cancel APIs.
    major_statuses = {
        TripStatus.STARTED,
        TripStatus.IN_TRANSIT,
        TripStatus.DELIVERED,
        TripStatus.CANCELLED,
    }

    if data.status in major_statuses and data.status.value != trip.trip_status:
        trip = update_trip_status(db, trip, data.status)

    tracking = Tracking(trip_id=trip_id, **data.model_dump())
    db.add(tracking)
    db.commit()
    db.refresh(tracking)
    return tracking


@router.get("/{trip_id}/tracking", response_model=list[TrackingResponse])
def get_tracking(
    trip_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    if not db.get(Trip, trip_id):
        raise HTTPException(404, "Trip not found")
    return (
        db.query(Tracking)
        .filter(Tracking.trip_id == trip_id)
        .order_by(Tracking.timestamp.asc())
        .all()
    )
