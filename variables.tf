# AWS Academy deployment region
variable "aws_region" {
  description = "AWS region for deploying infrastructure"
  type        = string
  default     = "us-east-1"
}

# Used when naming AWS resources
variable "project_name" {
  description = "Name of the application"
  type        = string
  default     = "pokestorage"
}

# Name of the PostgreSQL database
variable "db_name" {
  description = "Name of the application database"
  type        = string
  default     = "pokestorage_db"
}

# PostgreSQL master username
variable "db_username" {
  description = "Database administrator username"
  type        = string
  default     = "pokestorage_admin"
}

# Database password supplied through GitHub Secrets
variable "db_password" {
  description = "Password for the PostgreSQL database"
  type        = string
  sensitive   = true
  ephemeral   = true

  validation {
    condition     = length(var.db_password) >= 12
    error_message = "Database password must contain at least 12 characters."
  }
}
