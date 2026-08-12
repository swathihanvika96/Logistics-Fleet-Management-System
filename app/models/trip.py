from datetime import datetime
from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False, index=True)
    driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=False, index=True)
    source = Column(String(150), nullable=False, index=True)
    destination = Column(String(150), nullable=False, index=True)
    start_date = Column(Date, nullable=False, index=True)
    expected_delivery_date = Column(Date, nullable=False)
    distance = Column(Float, nullable=False)
    trip_status = Column(String(30), default="Scheduled", nullable=False, index=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    vehicle = relationship("Vehicle", back_populates="trips")
    driver = relationship("Driver", back_populates="trips")
    created_by_user = relationship("User", back_populates="trips")
    fuels = relationship("Fuel", back_populates="trip")
    tracking = relationship("Tracking", back_populates="trip", cascade="all, delete-orphan")
