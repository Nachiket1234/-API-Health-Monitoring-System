from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db, engine, Base
from app.models import Endpoint, HealthCheck
from app.schemas import EndpointCreate, EndpointUpdate, EndpointResponse, HealthCheckResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Health Monitor")

@app.get("/")
def root():
    return {"message": "API Health Monitoring System"}

@app.post("/endpoints", response_model=EndpointResponse)
def create_endpoint(endpoint: EndpointCreate, db: Session = Depends(get_db)):
    db_endpoint = Endpoint(**endpoint.model_dump())
    db.add(db_endpoint)
    db.commit()
    db.refresh(db_endpoint)
    return db_endpoint

@app.get("/endpoints", response_model=List[EndpointResponse])
def list_endpoints(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    endpoints = db.query(Endpoint).offset(skip).limit(limit).all()
    return endpoints

@app.get("/endpoints/{endpoint_id}", response_model=EndpointResponse)
def get_endpoint(endpoint_id: int, db: Session = Depends(get_db)):
    endpoint = db.query(Endpoint).filter(Endpoint.id == endpoint_id).first()
    if not endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")
    return endpoint

@app.put("/endpoints/{endpoint_id}", response_model=EndpointResponse)
def update_endpoint(endpoint_id: int, endpoint_update: EndpointUpdate, db: Session = Depends(get_db)):
    db_endpoint = db.query(Endpoint).filter(Endpoint.id == endpoint_id).first()
    if not db_endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")
    
    update_data = endpoint_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_endpoint, key, value)
    
    db.commit()
    db.refresh(db_endpoint)
    return db_endpoint

@app.delete("/endpoints/{endpoint_id}")
def delete_endpoint(endpoint_id: int, db: Session = Depends(get_db)):
    db_endpoint = db.query(Endpoint).filter(Endpoint.id == endpoint_id).first()
    if not db_endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")
    
    db.delete(db_endpoint)
    db.commit()
    return {"message": "Endpoint deleted"}

@app.get("/endpoints/{endpoint_id}/health-checks", response_model=List[HealthCheckResponse])
def get_health_checks(endpoint_id: int, skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    checks = db.query(HealthCheck).filter(
        HealthCheck.endpoint_id == endpoint_id
    ).order_by(HealthCheck.checked_at.desc()).offset(skip).limit(limit).all()
    return checks

@app.get("/health-checks/recent", response_model=List[HealthCheckResponse])
def get_recent_health_checks(limit: int = 100, db: Session = Depends(get_db)):
    checks = db.query(HealthCheck).order_by(
        HealthCheck.checked_at.desc()
    ).limit(limit).all()
    return checks
