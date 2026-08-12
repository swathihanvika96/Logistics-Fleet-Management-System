from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models.driver import Driver
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.driver import DriverCreate, DriverResponse, DriverUpdate

router = APIRouter(prefix="/drivers", tags=["Drivers"])


@router.post("", response_model=DriverResponse, status_code=201)
def create_driver(
    data: DriverCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER)),
):
    if db.query(Driver).filter(Driver.license_number == data.license_number).first():
        raise HTTPException(409, "License number must be unique")
    if db.query(Driver).filter(Driver.email == data.email).first():
        raise HTTPException(409, "Driver email already exists")
    if data.license_expiry < date.today():
        raise HTTPException(400, "License expiry date must be in the future")

    driver = Driver(**data.model_dump())
    db.add(driver)
    db.commit()
    db.refresh(driver)
    return driver


@router.get("", response_model=PaginatedResponse)
def list_drivers(
    name: str | None = None,
    status: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(Driver)
    if name:
        query = query.filter(Driver.name.ilike(f"%{name}%"))
    if status:
        query = query.filter(Driver.status == status)

    total = query.count()
    data = query.offset((page - 1) * limit).limit(limit).all()
    return {"total_records": total, "current_page": page, "limit": limit, "data": data}


@router.get("/{driver_id}", response_model=DriverResponse)
def get_driver(driver_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    driver = db.get(Driver, driver_id)
    if not driver:
        raise HTTPException(404, "Driver not found")
    return driver


@router.put("/{driver_id}", response_model=DriverResponse)
def update_driver(
    driver_id: int,
    data: DriverUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER)),
):
    driver = db.get(Driver, driver_id)
    if not driver:
        raise HTTPException(404, "Driver not found")

    if data.license_number and data.license_number != driver.license_number:
        if db.query(Driver).filter(Driver.license_number == data.license_number).first():
            raise HTTPException(409, "License number must be unique")

    if data.license_expiry and data.license_expiry < date.today():
        raise HTTPException(400, "License expiry date must be in the future")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(driver, key, value)

    db.commit()
    db.refresh(driver)
    return driver
