output "ec2_public_ip" {
  description = "Public IP of the EC2 instance"
  value       = aws_instance.app_server.public_ip
}

output "rds_endpoint" {
  description = "RDS instance endpoint"
  value       = aws_db_instance.postgres.endpoint
}

output "api_url" {
  description = "API URL"
  value       = "http://${aws_instance.app_server.public_ip}:8000"
}
