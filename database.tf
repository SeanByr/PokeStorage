# Group the existing default subnets for RDS
resource "aws_db_subnet_group" "database" {
  name       = "${var.project_name}-db-subnets"
  subnet_ids = data.aws_subnets.default.ids

  tags = {
    Name = "${var.project_name}-db-subnets"
  }
}
