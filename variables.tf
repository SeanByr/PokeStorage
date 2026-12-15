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
