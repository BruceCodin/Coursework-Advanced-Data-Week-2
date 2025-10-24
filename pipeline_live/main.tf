# Configure AWS Provider
provider "aws" {
  region = var.aws_region
}

# Get the default VPC (Virtual Private Cloud) - Cohort 20 VPC
data "aws_vpc" "cohort_vpc" {
  id = "vpc-01b7a51a09d27de04"
}

# Get all subnets in the VPC - Cohort 20 Subnets
data "aws_subnets" "cohort_subnets" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.cohort_vpc.id]
  }
}

# DB Subnet Group - Tells RDS which subnets (Cohort 20 subnets) it can use
resource "aws_db_subnet_group" "museum_subnet_group" {
  name       = "c20-bruce-museum-db-subnet-group"
  subnet_ids = data.aws_subnets.cohort_subnets.ids

  tags = {
    Name = "c20-bruce-museum-db-subnet-group"
  }
}

# Security Group - Controls who can access the database
resource "aws_security_group" "museum_db_sg" {
  name        = "c20-bruce-museum-db-security-group"
  description = "Allow PostgreSQL access"
  vpc_id      = data.aws_vpc.cohort_vpc.id

  # Ingress rule - Allow incoming connections on port 5432 (PostgreSQL)
  ingress {
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]  # WARNING: This allows access from anywhere!
  }

  # Egress rule - Allow outgoing connections
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "c20-bruce-museum-db-sg"
  }
}

# RDS PostgreSQL Instance - The actual database
resource "aws_db_instance" "museum_db" {
  identifier        = "c20-bruce-museum-database"
  engine            = "postgres"
  engine_version    = "16.3"
  instance_class    = var.db_instance_class
  allocated_storage = 20
  storage_type      = "gp2"

  db_name  = var.db_name
  username = var.db_username
  password = var.db_password

  vpc_security_group_ids = [aws_security_group.museum_db_sg.id]
  db_subnet_group_name   = aws_db_subnet_group.museum_subnet_group.name

  publicly_accessible = true
  skip_final_snapshot = true

  tags = {
    Name = "C20 Bruce Museum Database"
  }
}

### EC2 Instance  ###
# Get the latest Amazon Linux 2023 AMI
data "aws_ami" "amazon_linux" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["al2023-ami-*-x86_64"]
  }
}

# Security Group for EC2 - Controls access to your pipeline instance
resource "aws_security_group" "pipeline_ec2_sg" {
  name        = "c20-bruce-pipeline-ec2-sg"
  description = "Allow SSH and outbound traffic for pipeline"
  vpc_id      = data.aws_vpc.cohort_vpc.id

  # Allow SSH from anywhere (so you can connect)
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Allow all outbound traffic (so EC2 can reach Kafka and RDS)
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "c20-bruce-pipeline-ec2-sg"
  }
}

# EC2 Instance for running the pipeline
resource "aws_instance" "pipeline_ec2" {
  ami           = data.aws_ami.amazon_linux.id
  instance_type = "t2.micro"  # Free tier eligible
  
  key_name = var.ec2_key_name  # key name for SSH access
  
  vpc_security_group_ids = [aws_security_group.pipeline_ec2_sg.id]
  
  # Use first available subnet
  subnet_id = data.aws_subnets.cohort_subnets.ids[0]

  associate_public_ip_address = true # Have AWS generate us a public IP

  tags = {
    Name = "c20-bruce-kafka-pipeline-ec2"
  }
}

# Output the EC2 public IP
output "ec2_public_ip" {
  value       = aws_instance.pipeline_ec2.public_ip
  description = "Public IP of the EC2 instance"
}


# Output the database endpoint
output "db_endpoint" {
  value       = aws_db_instance.museum_db.endpoint
  description = "The connection endpoint for the RDS instance"
}

output "db_name" {
  value       = aws_db_instance.museum_db.db_name
  description = "The database name"
}