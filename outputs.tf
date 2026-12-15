# Public address of the application
output "application_url" {
  description = "Public URL of the application"
  value       = "http://${aws_instance.backend.public_ip}"
}

# Instance ID used for automated deployment
output "instance_id" {
  description = "EC2 instance ID"
  value       = aws_instance.backend.id
}

# Database address used by the backend
output "database_host" {
  description = "PostgreSQL database hostname"
  value       = aws_db_instance.postgres.address
}
