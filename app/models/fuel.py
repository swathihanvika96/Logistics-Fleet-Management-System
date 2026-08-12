from datetime import datetime
from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class Fuel(Base):
    __tablename__ = "fuel"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=True, index=True)
    fuel_type = Column(String(50), nullable=False)
    quantity = Column(Float, nullable=False)
    price_per_litre = Column(Float, nullable=False)
    total_cost = Column(Float, nullable=False)
    fuel_date = Column(Date, nullable=False)

    vehicle = relationship("Vehicle", back_populates="fuels")
    trip = relationship("Trip", back_populates="fuels")
