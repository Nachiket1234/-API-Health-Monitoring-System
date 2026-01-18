import time
import httpx
import schedule
import logging
from datetime import datetime
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Endpoint, HealthCheck, HealthStatus
from app.alerting import email_alert

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def perform_health_check(endpoint: Endpoint, db: Session):
    logger.info(f"Checking health for: {endpoint.name} ({endpoint.url})")
    
    start_time = time.time()
    status = HealthStatus.UNKNOWN
    response_time_ms = None
    status_code = None
    error_message = None
    
    try:
        with httpx.Client() as client:
            response = client.request(
                method=endpoint.method,
                url=endpoint.url,
                timeout=endpoint.timeout_seconds,
                follow_redirects=True
            )
            
            response_time_ms = int((time.time() - start_time) * 1000)
            status_code = response.status_code
            
            if status_code == endpoint.expected_status_code:
                status = HealthStatus.UP
            else:
                status = HealthStatus.DOWN
                error_message = f"Unexpected status code: {status_code}"
                
    except httpx.TimeoutException:
        response_time_ms = int((time.time() - start_time) * 1000)
        status = HealthStatus.DOWN
        error_message = "Request timeout"
    except Exception as e:
        response_time_ms = int((time.time() - start_time) * 1000)
        status = HealthStatus.DOWN
        error_message = str(e)
    
    health_check = HealthCheck(
        endpoint_id=endpoint.id,
        status=status,
        response_time_ms=response_time_ms,
        status_code=status_code,
        error_message=error_message,
        checked_at=datetime.utcnow()
    )
    
    db.add(health_check)
    db.commit()
    
    check_status_change(endpoint, health_check, db)
    
    logger.info(f"Health check completed for {endpoint.name}: {status.value}")
    return health_check

def check_status_change(endpoint: Endpoint, current_check: HealthCheck, db: Session):
    previous_check = db.query(HealthCheck).filter(
        HealthCheck.endpoint_id == endpoint.id,
        HealthCheck.id != current_check.id
    ).order_by(HealthCheck.checked_at.desc()).first()
    
    if previous_check and previous_check.status != current_check.status:
        logger.warning(
            f"Status change detected for {endpoint.name}: "
            f"{previous_check.status.value} -> {current_check.status.value}"
        )
        
        email_alert.send_alert(
            to_email=endpoint.alert_email,
            endpoint_name=endpoint.name,
            endpoint_url=endpoint.url,
            old_status=previous_check.status.value,
            new_status=current_check.status.value,
            error_message=current_check.error_message
        )

def run_all_checks():
    db = SessionLocal()
    try:
        endpoints = db.query(Endpoint).filter(Endpoint.is_active == True).all()
        logger.info(f"Running health checks for {len(endpoints)} endpoints")
        
        for endpoint in endpoints:
            perform_health_check(endpoint, db)
    except Exception as e:
        logger.error(f"Error running health checks: {str(e)}")
    finally:
        db.close()

def start_worker():
    logger.info("Starting health check worker...")
    
    schedule.every(60).seconds.do(run_all_checks)
    
    run_all_checks()
    
    logger.info("Worker started. Running checks every 60 seconds.")
    
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    start_worker()
