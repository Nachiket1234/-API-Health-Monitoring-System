#!/bin/bash
set -e

# Update system
apt-get update
apt-get upgrade -y

# Install Python and dependencies
apt-get install -y python3 python3-pip python3-venv git

# Create app directory
mkdir -p /home/ubuntu/app
cd /home/ubuntu/app

# Clone or copy application code (for now, we'll create placeholder)
cat > requirements.txt << 'EOF'
fastapi==0.109.0
uvicorn[standard]==0.27.0
sqlalchemy==2.0.25
psycopg2-binary==2.9.9
alembic==1.13.1
pydantic==2.5.3
pydantic-settings==2.1.0
httpx==0.26.0
boto3==1.34.34
python-dotenv==1.0.0
schedule==1.2.1
EOF

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file
cat > .env << EOF
DATABASE_URL=postgresql://${db_user}:${db_password}@${db_host}:5432/${db_name}
AWS_REGION=${aws_region}
SES_FROM_EMAIL=${ses_from_email}
CHECK_INTERVAL_SECONDS=60
EOF

# Set permissions
chown -R ubuntu:ubuntu /home/ubuntu/app

# Create systemd service for API
cat > /etc/systemd/system/health-monitor-api.service << 'EOF'
[Unit]
Description=Health Monitor API
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/app
Environment="PATH=/home/ubuntu/app/venv/bin"
ExecStart=/home/ubuntu/app/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Create systemd service for Worker
cat > /etc/systemd/system/health-monitor-worker.service << 'EOF'
[Unit]
Description=Health Monitor Worker
After=network.target health-monitor-api.service

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/app
Environment="PATH=/home/ubuntu/app/venv/bin"
ExecStart=/home/ubuntu/app/venv/bin/python -m app.worker
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Note: Services will be started manually after code deployment
echo "Setup complete. Remember to deploy application code and start services."
