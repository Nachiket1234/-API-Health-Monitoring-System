# System Design Documentation

## High-Level Architecture

The API Health Monitoring System is built on a simple three-tier architecture:

1. **Application Layer**: FastAPI web server handling API requests
2. **Processing Layer**: Background worker performing health checks
3. **Data Layer**: PostgreSQL database storing configurations and results

## Component Interactions

```
User → FastAPI API → PostgreSQL ← Health Check Worker → External APIs
                                            ↓
                                         AWS SES → Email Alerts
```

### Data Flow

1. **Configuration Flow**:
   - User creates endpoint via API POST request
   - FastAPI validates and stores in PostgreSQL
   - Worker picks up active endpoints on next cycle

2. **Health Check Flow**:
   - Worker queries active endpoints from database
   - Makes HTTP request to each endpoint
   - Records result (status, response time, errors) to database
   - Compares with previous check to detect status change
   - If status changed, triggers email alert via SES

3. **Query Flow**:
   - User requests health check history via API
   - FastAPI queries database for historical records
   - Returns JSON response with check results

## Health Check Logic

```python
for each active endpoint:
    start_time = now()
    try:
        response = http_request(endpoint.url, timeout=endpoint.timeout)
        if response.status_code == endpoint.expected_status_code:
            status = UP
        else:
            status = DOWN
    except timeout/error:
        status = DOWN
    
    save_check_result(status, response_time, error)
    
    if status != previous_status:
        send_email_alert()
```

## State Change Detection

Status changes are detected by comparing the current health check with the most recent previous check:

- **UP → DOWN**: Service became unavailable (trigger alert)
- **DOWN → UP**: Service recovered (trigger alert)
- **UP → UP** or **DOWN → DOWN**: No change (no alert)

This prevents alert spam while ensuring users are notified of meaningful changes.

## AWS Deployment Architecture

```
Internet
    ↓
Internet Gateway
    ↓
VPC (10.0.0.0/16)
    ↓
Public Subnet (10.0.1.0/24)
    ↓
EC2 Instance (App + Worker)
    ↓
Private Connection
    ↓
RDS PostgreSQL (10.0.2.0/24)
```

### Network Design

- **VPC**: Isolated network environment
- **Public Subnets**: Two subnets in different AZs for RDS requirement
- **Internet Gateway**: Allows EC2 to communicate with internet
- **Security Groups**: 
  - App SG: Allows inbound 8000 (API) and 22 (SSH)
  - RDS SG: Allows inbound 5432 only from App SG

### Compute Resources

- **EC2 t2.micro**: Runs both API server and worker process
  - API: uvicorn server on port 8000
  - Worker: Background Python process
  - Both managed as systemd services

### Database

- **RDS PostgreSQL t3.micro**: 
  - 20GB storage
  - Not publicly accessible
  - Automatic backups enabled
  - Two tables: endpoints, health_checks

### IAM Permissions

- EC2 instance role with SES permissions:
  - `ses:SendEmail`
  - `ses:SendRawEmail`
- Follows principle of least privilege

## Scalability Considerations

### Current Limitations (Single Instance)
- Max ~100-200 endpoints with 60s checks
- Single point of failure
- Limited by single instance CPU/memory

### Scaling Path

**Horizontal Scaling (10,000+ endpoints)**:

1. **Worker Scaling**:
   - Replace schedule with distributed task queue (Celery + SQS)
   - Multiple worker instances processing checks in parallel
   - Each worker handles subset of endpoints

2. **API Scaling**:
   - Add Application Load Balancer
   - Auto Scaling Group with multiple EC2 instances
   - Session-less design allows easy horizontal scaling

3. **Database Scaling**:
   - Connection pooling (pgBouncer)
   - Read replicas for historical queries
   - Partition health_checks table by date
   - Archive old data to S3

4. **Caching**:
   - Redis/ElastiCache for frequently accessed data
   - Cache endpoint configurations
   - Cache recent health check summaries

**Vertical Scaling (Short-term)**:
- Increase EC2 instance size
- Increase RDS instance size
- Good for 1,000-2,000 endpoints

## Reliability & Failure Handling

### Current Mechanisms

1. **Timeouts**: Each check has configurable timeout (prevents hanging)
2. **Error Handling**: All exceptions caught and logged
3. **Service Restart**: systemd automatically restarts failed services
4. **Database Transactions**: Ensures data consistency

### Production Improvements

1. **High Availability**:
   - Multi-AZ RDS deployment
   - Multiple API instances across AZs
   - Health checks on API itself

2. **Monitoring**:
   - CloudWatch metrics for CPU, memory, disk
   - CloudWatch Logs for application logs
   - Alarms for worker failures

3. **Backups**:
   - RDS automated backups (7-day retention)
   - Manual snapshots before changes

4. **Retry Logic**:
   - Retry failed checks before marking DOWN
   - Exponential backoff for transient errors

## Security Considerations

1. **Network Isolation**: Database not publicly accessible
2. **Least Privilege IAM**: Minimal required permissions
3. **Secret Management**: Passwords in Terraform variables (should use Secrets Manager)
4. **API Authentication**: Not implemented (needed for production)
5. **HTTPS**: Not configured (would use ALB + ACM certificate)

## Trade-offs & Assumptions

### Assumptions
- Users can receive emails (SES configured, verified)
- Monitoring internal APIs is acceptable (all have internet access)
- 60-second check frequency is sufficient
- Single region deployment is acceptable

### Trade-offs

**Simple vs. Scalable**:
- Chose: Simple single-instance for clear demonstration
- Could have: Started with Lambda + DynamoDB for serverless
- Reasoning: Easier to understand, cheaper, sufficient for internship scope

**Schedule vs. Task Queue**:
- Chose: Python schedule library
- Could have: Celery + Redis/SQS
- Reasoning: Simpler setup, fewer dependencies, clear upgrade path

**Email vs. Multiple Channels**:
- Chose: SES email only
- Could have: Webhook, Slack, PagerDuty integrations
- Reasoning: Email is universal, SES is free tier eligible

**SQLAlchemy vs. Raw SQL**:
- Chose: SQLAlchemy ORM
- Could have: Raw SQL queries
- Reasoning: Type safety, easier migrations, FastAPI integration

## Cost Estimation (AWS Free Tier)

- EC2 t2.micro: Free tier (750 hours/month)
- RDS t3.micro: Free tier (750 hours/month)
- SES: Free for EC2-originated emails (62,000/month)
- Data transfer: Minimal
- **Estimated monthly cost**: $0-5 within free tier

## Operational Runbook

### Deploying Updates
1. SSH to EC2 instance
2. Pull latest code
3. Restart services: `sudo systemctl restart health-monitor-{api,worker}`

### Investigating Alert Issues
1. Check worker logs: `journalctl -u health-monitor-worker -n 100`
2. Check SES quota in AWS console
3. Verify email address verified in SES

### Database Maintenance
1. Connect: `psql -h <RDS_ENDPOINT> -U dbadmin -d healthmonitor`
2. Check table sizes: `SELECT pg_size_pretty(pg_total_relation_size('health_checks'));`
3. Clean old data: `DELETE FROM health_checks WHERE checked_at < NOW() - INTERVAL '30 days';`

### Scaling Up
1. Update Terraform variables (instance size)
2. Run `terraform apply`
3. Services will restart automatically
