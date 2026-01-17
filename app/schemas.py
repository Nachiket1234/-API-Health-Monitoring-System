from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime

class EndpointCreate(BaseModel):
    name: str
    url: str
    method: str = "GET"
    timeout_seconds: int = 10
    check_interval_seconds: int = 60
    expected_status_code: int = 200
    alert_email: str

class EndpointUpdate(BaseModel):
    name: Optional[str] = None
    url: Optional[str] = None
    method: Optional[str] = None
    timeout_seconds: Optional[int] = None
    check_interval_seconds: Optional[int] = None
    expected_status_code: Optional[int] = None
    alert_email: Optional[str] = None
    is_active: Optional[bool] = None

class EndpointResponse(BaseModel):
    id: int
    name: str
    url: str
    method: str
    timeout_seconds: int
    check_interval_seconds: int
    expected_status_code: int
    alert_email: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class HealthCheckResponse(BaseModel):
    id: int
    endpoint_id: int
    status: str
    response_time_ms: Optional[int]
    status_code: Optional[int]
    error_message: Optional[str]
    checked_at: datetime
    
    class Config:
        from_attributes = True
