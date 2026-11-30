variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  type    = string
  default = "shopnova"
}

variable "environment" {
  type    = string
  default = "dev"
}

variable "frontend_bucket_name" {
  description = "Must be globally unique"
  type        = string
}
