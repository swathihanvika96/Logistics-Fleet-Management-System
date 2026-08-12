from datetime import date
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.driver import Driver
from app.models.enums import DriverStatus, TripStatus, VehicleStatus
from app.models.tracking import Tracking
from app.models.trip import Trip
from app.models.vehicle import Vehicle
from app.schemas.trip import TripCreate


ACTIVE_TRIP_STATUSES = [
    TripStatus.SCHEDULED.value,
    TripStatus.STARTED.value,
    TripStatus.IN_TRANSIT.value,
]


def validate_trip_resources(db: Session, data: TripCreate):
    vehicle = db.get(Vehicle, data.vehicle_id)
    if not vehicle:
        raise HTTPException(404, "Vehicle not found")

    driver = db.get(Driver, data.driver_id)
    if not driver:
        raise HTTPException(404, "Driver not found")

    if vehicle.status == VehicleStatus.MAINTENANCE.value:
        raise HTTPException(400, "Vehicle under maintenance cannot be assigned")

    if vehicle.status == VehicleStatus.INACTIVE.value:
        raise HTTPException(400, "Inactive vehicle cannot be assigned")

    if driver.status == DriverStatus.INACTIVE.value:
        raise HTTPException(400, "Inactive driver cannot be assigned")

    if driver.license_expiry < date.today():
        raise HTTPException(400, "Driver license has expired")

    vehicle_active = db.query(Trip).filter(
        Trip.vehicle_id == data.vehicle_id,
        Trip.trip_status.in_(ACTIVE_TRIP_STATUSES),
    ).first()
    if vehicle_active:
        raise HTTPException(400, "Vehicle already has an active trip")

    driver_active = db.query(Trip).filter(
        Trip.driver_id == data.driver_id,
        Trip.trip_status.in_(ACTIVE_TRIP_STATUSES),
    ).first()
    if driver_active:
        raise HTTPException(400, "Driver already has an active trip")

    if data.expected_delivery_date < data.start_date:
        raise HTTPException(400, "Expected delivery date cannot be before start date")

    return vehicle, driver


def create_trip(db: Session, data: TripCreate, user_id: int):
    vehicle, driver = validate_trip_resources(db, data)

    trip = Trip(
        **data.model_dump(),
        trip_status=TripStatus.SCHEDULED.value,
        created_by=user_id,
    )
    db.add(trip)
    db.flush()

    vehicle.status = VehicleStatus.ASSIGNED.value

    # Creation is a major trip event, so keep history.
    db.add(
        Tracking(
            trip_id=trip.id,
            location=data.source,
            status=TripStatus.SCHEDULED.value,
            remarks="Trip scheduled",
        )
    )

    db.commit()
    db.refresh(trip)
    return trip


def update_trip_status(db: Session, trip: Trip, new_status: TripStatus):
    if trip.trip_status == TripStatus.DELIVERED.value:
        raise HTTPException(400, "Completed trips cannot be changed")

    if trip.trip_status == TripStatus.CANCELLED.value:
        raise HTTPException(400, "Cancelled trips cannot be changed")

    allowed = {
        TripStatus.STARTED.value: [TripStatus.SCHEDULED.value],
        TripStatus.IN_TRANSIT.value: [
            TripStatus.STARTED.value,
            TripStatus.SCHEDULED.value,
        ],
        TripStatus.DELIVERED.value: [
            TripStatus.STARTED.value,
            TripStatus.IN_TRANSIT.value,
        ],
        TripStatus.CANCELLED.value: [
            TripStatus.SCHEDULED.value,
            TripStatus.STARTED.value,
            TripStatus.IN_TRANSIT.value,
        ],
    }

    if trip.trip_status not in allowed.get(new_status.value, []):
        raise HTTPException(
            400,
            f"Cannot change trip from {trip.trip_status} to {new_status.value}",
        )

    trip.trip_status = new_status.value

    if new_status in [TripStatus.DELIVERED, TripStatus.CANCELLED]:
        trip.vehicle.status = VehicleStatus.AVAILABLE.value
    elif new_status in [TripStatus.STARTED, TripStatus.IN_TRANSIT]:
        trip.vehicle.status = VehicleStatus.ASSIGNED.value

    db.add(
        Tracking(
            trip_id=trip.id,
            location=trip.destination if new_status == TripStatus.DELIVERED else trip.source,
            status=new_status.value,
            remarks=f"Trip status changed to {new_status.value}",
        )
    )

    db.commit()
    db.refresh(trip)
    return trip
