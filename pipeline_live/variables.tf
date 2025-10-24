# Defines the aws region (in case you need to move it later)
variable "aws_region" {
  description = "AWS region to deploy to"
  type        = string
  default     = "eu-west-2"
}

# Defines the database name (in case you need to rename it later)
variable "db_name" {
  description = "Name of the PostgreSQL database"
  type        = string
  default     = "museum"
}

# Defines the database username (in case you need to rename it later)
variable "db_username" {
  description = "Master username for the database"
  type        = string
  default     = "postgres"
}

# Defines the database password (this should be here and not hardcoded in main.tf)
variable "db_password" {
  description = "Master password for the database"
  type        = string
  sensitive   = true # Marking as sensitive to avoid accidental exposure (e.g., in logs or console)
}

# Defines the database instance class (size of the database essentially)
# Could be changed later depending on how big your database is
variable "db_instance_class" {
  description = "RDS instance type"
  type        = string
  default     = "db.t3.micro"
}

variable "ec2_key_name" {
  description = "Name of the EC2 key pair"
  type        = string
  sensitive   = true # Marking as sensitive to avoid accidental exposure (e.g., in logs or console)
}