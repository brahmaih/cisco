from sqlalchemy import Column, Integer, String

from app.database import Base


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)
    device_type = Column(String, nullable=False)
    ip_address = Column(String, unique=True, nullable=False)
    status = Column(String, nullable=False, default="offline")
