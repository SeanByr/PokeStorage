data "aws_ami" "amazon_linux" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["al2023-ami-2023.*-kernel-*-x86_64"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }

  filter {
    name   = "state"
    values = ["available"]
  }
}

# EC2 instance responsible for hosting the FastAPI backend
resource "aws_instance" "backend" {
  ami           = data.aws_ami.amazon_linux.id
  instance_type = "t3.micro"

  # Use an existing subnet within the default VPC
  subnet_id                   = sort(data.aws_subnets.default.ids)[0]
  associate_public_ip_address = true

  # Attach the backend security group
  vpc_security_group_ids = [aws_security_group.backend.id]

  # Use the existing AWS Academy instance profile
  iam_instance_profile = "LabInstanceProfile"

  # Install Docker and configure Nginx during startup
  user_data                   = file("${path.module}/scripts/setup-ec2.sh")
  user_data_replace_on_change = true

  # Wait for outbound access before installing packages
  depends_on = [
    aws_vpc_security_group_egress_rule.backend_outbound
  ]

  # Configure the instance's primary storage
  root_block_device {
    volume_size           = 8
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }

  # Require secure access to instance metadata
  metadata_options {
    http_tokens = "required"
  }

  tags = {
    Name = "${var.project_name}-backend"
  }
}
