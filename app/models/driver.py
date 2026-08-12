from sqlalchemy import Column, Date, Float, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class Driver(Base):
    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(30), nullable=False)
    license_number = Column(String(100), unique=True, nullable=False, index=True)
    license_expiry = Column(Date, nullable=False)
    experience = Column(Float, nullable=False)
    status = Column(String(30), default="Active", nullable=False)

    trips = relationship("Trip", back_populates="driver")