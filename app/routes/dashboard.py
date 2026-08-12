from collections import defaultdict

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_roles
from app.models.driver import Driver
from app.models.enums import UserRole
from app.models.fuel import Fuel
from app.models.maintenance import Maintenance
from app.models.trip import Trip
from app.models.user import User
from app.models.vehicle import Vehicle

router = APIRouter(prefix="/dashboard", tags=["Dashboard & Reports"])


@router.get("")
def dashboard(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    return {
        "total_vehicles": db.query(Vehicle).count(),
        "available_vehicles": db.query(Vehicle).filter(Vehicle.status == "Available").count(),
        "vehicles_under_maintenance": db.query(Vehicle).filter(Vehicle.status == "Maintenance").count(),
        "total_drivers": db.query(Driver).count(),
        "active_drivers": db.query(Driver).filter(Driver.status == "Active").count(),
        "total_trips": db.query(Trip).count(),
        "completed_trips": db.query(Trip).filter(Trip.trip_status == "Delivered").count(),
        "cancelled_trips": db.query(Trip).filter(Trip.trip_status == "Cancelled").count(),
        "total_fuel_expenses": round(sum(f.total_cost for f in db.query(Fuel).all()), 2),
        "total_maintenance_expenses": round(sum(m.service_cost for m in db.query(Maintenance).all()), 2),
    }


@router.get("/vehicle-expenses")
def vehicle_expense_report(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    vehicles = db.query(Vehicle).all()
    fuel = db.query(Fuel).all()
    maintenance = db.query(Maintenance).all()

    fuel_map = defaultdict(float)
    maintenance_map = defaultdict(float)

    for row in fuel:
        fuel_map[row.vehicle_id] += row.total_cost

    for row in maintenance:
        maintenance_map[row.vehicle_id] += row.service_cost

    return [
        {
            "vehicle_id": v.id,
            "vehicle_number": v.vehicle_number,
            "fuel_expense": round(fuel_map[v.id], 2),
            "maintenance_expense": round(maintenance_map[v.id], 2),
            "total_expense": round(fuel_map[v.id] + maintenance_map[v.id], 2),
        }
        for v in vehicles
    ]


@router.get("/driver-trips")
def driver_trip_report(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    drivers = db.query(Driver).all()
    trips = db.query(Trip).all()
    trip_map = defaultdict(int)

    for trip in trips:
        trip_map[trip.driver_id] += 1

    return [
        {"driver_id": d.id, "driver_name": d.name, "total_trips": trip_map[d.id]}
        for d in drivers
    ]


@router.get("/monthly-fuel")
def monthly_fuel_report(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    rows = defaultdict(float)
    for item in db.query(Fuel).all():
        month = item.fuel_date.strftime("%Y-%m")
        rows[month] += item.total_cost

    return [
        {"month": month, "total_fuel_expense": round(rows[month], 2)}
        for month in sorted(rows)
    ]


@router.get("/monthly-maintenance")
def monthly_maintenance_report(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    rows = defaultdict(float)
    for item in db.query(Maintenance).all():
        month = item.service_date.strftime("%Y-%m")
        rows[month] += item.service_cost

    return [
        {"month": month, "total_maintenance_expense": round(rows[month], 2)}
        for month in sorted(rows)
    ]
