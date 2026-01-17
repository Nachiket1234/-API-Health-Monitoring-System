from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Enum
from datetime import datetime
from app.database import Base
import enum

class HealthStatus(str, enum.Enum):
    UP = "up"
    DOWN = "down"
    UNKNOWN = "unknown"

class Endpoint(Base):
    __tablename__ = "endpoints"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    url = Column(String, nullable=False)
    method = Column(String, default="GET")
    timeout_seconds = Column(Integer, default=10)
    check_interval_seconds = Column(Integer, default=60)
    expected_status_code = Column(Integer, default=200)
    alert_email = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class HealthCheck(Base):
    __tablename__ = "health_checks"
    
    id = Column(Integer, primary_key=True, index=True)
    endpoint_id = Column(Integer, nullable=False, index=True)
    status = Column(Enum(HealthStatus), nullable=False)
    response_time_ms = Column(Integer)
    status_code = Column(Integer)
    error_message = Column(Text)
    checked_at = Column(DateTime, default=datetime.utcnow, index=True)
