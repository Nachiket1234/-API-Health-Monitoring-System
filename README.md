# API Health Monitoring System

A self-hosted system for monitoring API endpoints. It periodically checks the health of your APIs and sends email alerts when they go down or come back up.

## Project Overview

This project monitors API endpoints by making HTTP requests at regular intervals (every 60 seconds). When an endpoint's status changes from up to down (or vice versa), it sends an email notification using AWS SES.

**Live Demo:** http://13.51.242.174:8000

### Key Features

- REST API to add/remove/update monitored endpoints
- Automatic health checks running in background
- Email alerts on status changes
- PostgreSQL database for storing endpoint configs and check history
- Deployed on AWS using Terraform (Infrastructure as Code)

## System Architecture

![EC2 Instance](image/ec2.png)
*EC2 instance running the FastAPI application*

![RDS Database](image/db.png)
*PostgreSQL database storing endpoint configurations*

![API Response](image/restapi.png)
*Live API responding successfully*

### Components:

1. **FastAPI Application** - REST API for managing endpoints
2. **Background Worker** - Runs health checks every 60 seconds
3. **PostgreSQL Database** - Stores endpoint data and check results
4. **AWS SES** - Sends email alerts
5. **AWS Infrastructure** - EC2, RDS, VPC (deployed via Terraform)

## How It Works

### API Endpoint Management

You can add any API endpoint you want to monitor through the REST API:

```bash
POST /endpoints
{
  "name": "Google",
  "url": "https://www.google.com",
  "method": "GET",
  "timeout_seconds": 5,
  "check_interval_seconds": 60,
  "expected_status_code": 200,
  "alert_email": "your-email@example.com"
}
```

### Health Checking Process

1. Worker fetches all active endpoints from database
2. Makes HTTP request to each endpoint
3. Records response time and status code
4. If status changes (up→down or down→up), sends email alert
5. Stores check results in database

### Database Schema

- **endpoints** - Stores API endpoints to monitor
- **health_checks** - Historical record of all checks performed

## Local Development

### Prerequisites

- Python 3.10 or higher
- PostgreSQL installed locally
- AWS account (for SES email)

### Setup Steps

1. Install dependencies:

```bash
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

2. Create a `.env` file:

```
DATABASE_URL=postgresql://user:password@localhost/healthmonitor
AWS_REGION=eu-north-1
SES_FROM_EMAIL=your-verified-email@example.com
```

3. Run the application:

```bash
uvicorn app.main:app --reload --port 8000
```

4. Run the worker (separate terminal):

```bash
python -m app.worker
```

### Testing the API

Visit http://localhost:8000 to see the welcome message.

Create an endpoint to monitor:

```bash
curl -X POST http://localhost:8000/endpoints \
  -H "Content-Type: application/json" \
  -d '{"name":"Test API","url":"https://httpbin.org/status/200","method":"GET","timeout_seconds":10,"check_interval_seconds":60,"expected_status_code":200,"alert_email":"you@example.com"}'
```

List all monitored endpoints:

```bash
curl http://localhost:8000/endpoints
```

## AWS Deployment

The system is deployed on AWS using Terraform for infrastructure automation.

![Terraform Deployment](image/terraform%20show%20output.png)
*Terraform successfully deployed all AWS resources*

### Infrastructure Components:

- **VPC** - Isolated network (10.0.0.0/16)
- **EC2** - t3.micro instance running Ubuntu
- **RDS** - PostgreSQL database (db.t3.micro)
- **Security Groups** - Firewall rules (HTTP on 8000, SSH on 22)
- **IAM Role** - Permissions for EC2 to send emails via SES

### Deployment Steps

1. Install Terraform and AWS CLI
2. Configure AWS credentials:

```bash
aws configure
```

3. Navigate to terraform directory and initialize:

```bash
cd terraform
terraform init
```

4. Deploy infrastructure:

```bash
terraform apply
```

5. Note the outputs (EC2 IP and RDS endpoint)
6. SSH into EC2 and set up the application:

```bash
ssh -i your-key.pem ubuntu@<EC2_IP>
```

The application is configured to start automatically using systemd services.

## Why I Made These Choices

### FastAPI

I chose FastAPI because it's simple and I'm familiar with it from previous projects. It's fast and has automatic API documentation.

### PostgreSQL

Used PostgreSQL because the data is relational - each endpoint has many health check records. It's also easy to query historical data.

### Background Worker

I separated the health checking into a background process so it doesn't slow down the API. The worker runs independently and checks endpoints every 60 seconds using the `schedule` library.

### Terraform

Used Terraform to automate AWS setup instead of clicking through the console. This makes it easy to recreate the infrastructure and document exactly what resources are being used.

### AWS Free Tier

Chose t3.micro instances and minimal resources to stay within AWS free tier limits.

## Project Structure

```
├── app/
│   ├── main.py          # FastAPI app
│   ├── models.py        # Database models
│   ├── schemas.py       # Request/response schemas
│   ├── database.py      # DB connection
│   ├── worker.py        # Health check background worker
│   ├── alerting.py      # Email notification system
│   └── config.py        # Settings
├── terraform/
│   ├── main.tf          # Provider config
│   ├── variables.tf     # Input variables
│   ├── outputs.tf       # Output values
│   ├── network.tf       # VPC setup
│   ├── ec2.tf          # EC2 instance
│   ├── rds.tf          # PostgreSQL database
│   └── iam.tf          # IAM roles
├── image/              # Screenshots
├── requirements.txt    # Python dependencies
├── .env.example       # Environment template
├── DESIGN.md          # Design documentation
├── DEPLOYMENT.md      # Deployment guide
└── README.md          # This file
```

## Future Improvements

If I had more time, I would add:

- Authentication for the API (currently anyone can access it)
- Web dashboard to view status visually
- Support for different check intervals per endpoint
- Slack or webhook notifications instead of just email
- Multiple workers for scalability
- Caching to reduce database queries

## License

This project was created for an internship assignment.
