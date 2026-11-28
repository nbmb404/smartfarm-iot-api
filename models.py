from sqlalchemy import Column, Integer, Float, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from database import Base


class Farm(Base):
    __tablename__ = "farms"

    id          = Column(Integer, primary_key=True)
    name        = Column(Text, nullable=False)
    location    = Column(Text)
    created_at  = Column(DateTime, server_default=func.now())


class Device(Base):
    __tablename__ = "devices"

    id          = Column(Integer, primary_key=True)
    farm_id     = Column(Integer, ForeignKey("farms.id"))
    name        = Column(Text, nullable=False)
    created_at  = Column(DateTime, server_default=func.now())


class SensorData(Base):
    __tablename__ = "sensor_data"

    id          = Column(Integer, primary_key=True)
    device_id   = Column(Integer, ForeignKey("devices.id"))
    temp        = Column(Float)
    humidity    = Column(Float)
    created_at  = Column(DateTime, server_default=func.now())


class Alert(Base):
    __tablename__ = "alerts"

    id          = Column(Integer, primary_key=True)
    message     = Column(Text)
    temp        = Column(Float)
    humidity    = Column(Float)
    created_at  = Column(DateTime, server_default=func.now())