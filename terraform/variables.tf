variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "eu-north-1"
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "api-health-monitor"
}

variable "db_password" {
  description = "Database password"
  type        = string
  sensitive   = true
}

variable "ses_from_email" {
  description = "Email address for SES sender"
  type        = string
}

variable "ssh_key_name" {
  description = "Name of SSH key pair for EC2 access"
  type        = string
}
