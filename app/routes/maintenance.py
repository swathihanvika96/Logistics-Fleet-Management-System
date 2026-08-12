from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models.enums import MaintenanceStatus, UserRole, VehicleStatus
from app.models.maintenance import Maintenance
from app.models.user import User
from app.models.vehicle import Vehicle
from app.schemas.maintenance import MaintenanceCreate, MaintenanceResponse, MaintenanceUpdate

router = APIRouter(prefix="/maintenance", tags=["Maintenance"])


@router.post("", response_model=MaintenanceResponse, status_code=201)
def create_maintenance(
    data: MaintenanceCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER)),
):
    vehicle = db.get(Vehicle, data.vehicle_id)
    if not vehicle:
        raise HTTPException(404, "Vehicle not found")

    if data.status == MaintenanceStatus.IN_PROGRESS:
        vehicle.status = VehicleStatus.MAINTENANCE.value

    maintenance = Maintenance(**data.model_dump())
    db.add(maintenance)
    db.commit()
    db.refresh(maintenance)
    return maintenance


@router.get("", response_model=list[MaintenanceResponse])
def list_maintenance(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return db.query(Maintenance).order_by(Maintenance.service_date.desc()).all()


@router.get("/vehicle/{vehicle_id}", response_model=list[MaintenanceResponse])
def vehicle_maintenance(
    vehicle_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    if not db.get(Vehicle, vehicle_id):
        raise HTTPException(404, "Vehicle not found")
    return db.query(Maintenance).filter(Maintenance.vehicle_id == vehicle_id).all()


@router.put("/{maintenance_id}", response_model=MaintenanceResponse)
def update_maintenance(
    maintenance_id: int,
    data: MaintenanceUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER)),
):
    maintenance = db.get(Maintenance, maintenance_id)
    if not maintenance:
        raise HTTPException(404, "Maintenance record not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(maintenance, key, value)

    vehicle = db.get(Vehicle, maintenance.vehicle_id)

    if maintenance.status == MaintenanceStatus.IN_PROGRESS.value:
        vehicle.status = VehicleStatus.MAINTENANCE.value
    elif maintenance.status == MaintenanceStatus.COMPLETED.value:
        vehicle.status = VehicleStatus.AVAILABLE.value
        if maintenance.current_km > vehicle.current_km:
            vehicle.current_km = maintenance.current_km

    db.commit()
    db.refresh(maintenance)
    return maintenance
