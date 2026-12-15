# Retrieve the existing default VPC
data "aws_vpc" "default" {
  default = true
}

# Retrieve the default subnets within the VPC
data "aws_subnets" "default" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.default.id]
  }

  filter {
    name   = "default-for-az"
    values = ["true"]
  }
}

# Security group for the EC2 backend
resource "aws_security_group" "backend" {
  name        = "${var.project_name}-backend-sg"
  description = "Security group for the FastAPI backend"
  vpc_id      = data.aws_vpc.default.id

  tags = {
    Name = "${var.project_name}-backend-sg"
  }
}

# Allow outbound connections for external APIs and dependencies
resource "aws_vpc_security_group_egress_rule" "backend_outbound" {
  security_group_id = aws_security_group.backend.id

  cidr_ipv4   = "0.0.0.0/0"
  ip_protocol = "-1"
}

# Security group for the RDS database
resource "aws_security_group" "database" {
  name        = "${var.project_name}-database-sg"
  description = "Security group for PostgreSQL"
  vpc_id      = data.aws_vpc.default.id

  tags = {
    Name = "${var.project_name}-database-sg"
  }
}

# Only allow PostgreSQL connections from the backend
resource "aws_vpc_security_group_ingress_rule" "database_postgres" {
  security_group_id            = aws_security_group.database.id
  referenced_security_group_id = aws_security_group.backend.id

  from_port   = 5432
  to_port     = 5432
  ip_protocol = "tcp"
}

# Allow incoming HTTP requests to Nginx
resource "aws_vpc_security_group_ingress_rule" "backend_http" {
  security_group_id = aws_security_group.backend.id

  cidr_ipv4   = "0.0.0.0/0"
  from_port   = 80
  to_port     = 80
  ip_protocol = "tcp"
}
