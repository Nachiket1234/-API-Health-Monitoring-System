## Deployment Instructions

### Prerequisites Checklist

- [X] AWS account with billing enabled
- [X] AWS CLI installed and configured (`aws configure`)
- [ ] Terraform installed (version 1.0+)
- [ ] SSH key pair created in AWS EC2 console
- [ ] Email address verified in AWS SES

### SES Email Verification

Before deployment, verify your sender email in AWS SES:

1. Go to AWS Console → Amazon SES → Verified identities
2. Click "Create identity"
3. Choose "Email address"
4. Enter your email (e.g., noreply@yourdomain.com)
5. Click verification link in email
6. Repeat for recipient emails if in SES sandbox mode

### Step-by-Step Deployment

#### 1. Prepare Terraform Variables

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`:

```hcl
aws_region     = "us-east-1"
project_name   = "api-health-monitor"
db_password    = "ChangeThisSecurePassword123!"
ses_from_email = "noreply@yourdomain.com"  # Must be verified in SES
ssh_key_name   = "my-ec2-key"  # Your EC2 key pair name
```

#### 2. Initialize and Deploy

```bash
# Initialize Terraform
terraform init

# Review planned changes
terraform plan

# Deploy infrastructure
terraform apply
# Type 'yes' when prompted
```

Wait 5-10 minutes for resources to be created.

#### 3. Get Outputs

```bash
terraform output
```

Note down:

- `ec2_public_ip`: Your server IP address
- `rds_endpoint`: Database connection string
- `api_url`: Your API endpoint

#### 4. Deploy Application Code

```bash
# SSH into EC2 instance
ssh -i ~/.ssh/your-key.pem ubuntu@<EC2_PUBLIC_IP>

# Upload code (from your local machine)
# Option A: Using scp
scp -i ~/.ssh/your-key.pem -r ../app ubuntu@<EC2_PUBLIC_IP>:/home/ubuntu/

# Option B: Using git (recommended)
cd /home/ubuntu/app
git clone https://github.com/yourusername/your-repo.git .
```

#### 5. Start Services

On the EC2 instance:

```bash
cd /home/ubuntu/app

# Activate virtual environment
source venv/bin/activate

# Install dependencies (if not already done)
pip install -r requirements.txt

# Verify .env file exists with correct values
cat .env

# Create database tables
python -c "from app.database import engine, Base; from app.models import Endpoint, HealthCheck; Base.metadata.create_all(bind=engine)"

# Start services
sudo systemctl start health-monitor-api
sudo systemctl start health-monitor-worker

# Enable services to start on boot
sudo systemctl enable health-monitor-api
sudo systemctl enable health-monitor-worker

# Check status
sudo systemctl status health-monitor-api
sudo systemctl status health-monitor-worker
```

#### 6. Verify Deployment

```bash
# From your local machine
curl http://<EC2_PUBLIC_IP>:8000/

# Should return: {"message":"API Health Monitoring System"}
```

#### 7. Create Your First Monitor

```bash
curl -X POST http://<EC2_PUBLIC_IP>:8000/endpoints \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Google",
    "url": "https://www.google.com",
    "method": "GET",
    "timeout_seconds": 10,
    "check_interval_seconds": 60,
    "expected_status_code": 200,
    "alert_email": "your-verified-email@example.com"
  }'
```

Wait 60 seconds and check the logs to see the health check run.

### Troubleshooting

#### Services not starting

```bash
# Check logs
journalctl -u health-monitor-api -n 50
journalctl -u health-monitor-worker -n 50

# Common issues:
# - Database connection: Check .env DATABASE_URL
# - Python packages: Reinstall requirements.txt
# - Permissions: Check file ownership with ls -la
```

#### Can't connect to API

```bash
# Check if service is running
sudo systemctl status health-monitor-api

# Check if port is listening
sudo netstat -tlnp | grep 8000

# Check security group allows port 8000
# AWS Console → EC2 → Security Groups → Inbound rules
```

#### Email alerts not sending

```bash
# Check worker logs for SES errors
journalctl -u health-monitor-worker | grep -i ses

# Verify SES email in AWS Console
# Check SES sending limits (sandbox mode limits)
# Verify IAM role has SES permissions
```

#### Database connection issues

```bash
# Test database connection from EC2
psql -h <RDS_ENDPOINT> -U dbadmin -d healthmonitor

# Check security group allows 5432 from EC2 instance
# Verify RDS is running in AWS Console
```

### Cleanup

To destroy all resources:

```bash
cd terraform
terraform destroy
# Type 'yes' when prompted
```

This will delete:

- EC2 instance
- RDS database
- VPC and networking
- Security groups
- IAM roles

**Warning**: This is irreversible. Database data will be lost.

### Cost Monitoring

After deployment:

1. Go to AWS Console → Billing → Bills
2. Monitor costs daily for first week
3. Set up billing alerts (recommended: $5 threshold)

### Production Recommendations

Before going to production:

- [ ] Enable HTTPS with Application Load Balancer + ACM certificate
- [ ] Add API authentication (API keys or OAuth)
- [ ] Use AWS Secrets Manager for database password
- [ ] Enable RDS automated backups
- [ ] Set up CloudWatch alarms
- [ ] Configure custom domain name
- [ ] Enable RDS Multi-AZ deployment
- [ ] Add WAF for DDoS protection
- [ ] Implement rate limiting on API
- [ ] Set up CI/CD pipeline
