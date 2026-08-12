from sqlalchemy import Column, Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class Maintenance(Base):
    __tablename__ = "maintenance"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False, index=True)
    service_type = Column(String(100), nullable=False)
    service_date = Column(Date, nullable=False)
    service_cost = Column(Float, nullable=False)
    current_km = Column(Float, nullable=False)
    description = Column(String(500), nullable=True)
    status = Column(String(30), default="Scheduled", nullable=False)

    vehicle = relationship("Vehicle", back_populates="maintenances")
