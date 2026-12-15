# Group the existing default subnets for RDS
resource "aws_db_subnet_group" "database" {
  name       = "${var.project_name}-db-subnets"
  subnet_ids = data.aws_subnets.default.ids

  tags = {
    Name = "${var.project_name}-db-subnets"
  }
}

# PostgreSQL database for PokeStorage
resource "aws_db_instance" "postgres" {
  identifier = "${var.project_name}-db"

  # Database engine and instance configuration
  engine         = "postgres"
  engine_version = "17"
  instance_class = "db.t3.micro"

  # Database credentials
  db_name             = var.db_name
  username            = var.db_username
  password_wo         = var.db_password
  password_wo_version = 1

  # Allocate encrypted storage
  allocated_storage = 20
  storage_type      = "gp3"
  storage_encrypted = true

  # Restrict database access to the backend
  publicly_accessible    = false
  db_subnet_group_name   = aws_db_subnet_group.database.name
  vpc_security_group_ids = [aws_security_group.database.id]

  # Use a single availability zone to reduce costs
  multi_az = false

  # Lab settings for a disposable development database
  backup_retention_period = 1
  skip_final_snapshot     = true
  deletion_protection     = false

  tags = {
    Name = "${var.project_name}-db"
  }
}
