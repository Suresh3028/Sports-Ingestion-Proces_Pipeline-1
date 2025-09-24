variable "aws_region" {
  description = "The AWS region to create resources in."
  type        = string
}

variable "s3_bucket_metadata" {
  description = "Name of the S3 bucket for metadata."
  type        = string
}

variable "s3_bucket_videos" {
  description = "Name of the S3 bucket for videos."
  type        = string
}

variable "s3_bucket_logs" {
  description = "Name of the S3 bucket for logs."
  type        = string
}

variable "ec2_key_pair_name" {
  description = "Name of the EC2 key pair for SSH access."
  type        = string
}


# variable "allowed_cidr" {
#   description = "CIDR allowed to SSH into EC2"
#   type        = string
#   default     = "0.0.0.0/0" # or your IP range
# }

# variable "key_pair_name" {
#   description = "Name of existing EC2 key pair"
#   type        = string
#   default     = "aws_key_laptop" # replace with your key pair
# }

# variable "metadata_bucket" {
#   description = "S3 bucket for metadata"
#   type        = string
#   default     = "suresh-sports-metadata-bucket"
# }

# variable "videos_bucket" {
#   description = "S3 bucket for videos"
#   type        = string
#   default     = "suresh-sports-videos-bucket"
# }

# variable "processed_bucket" {
#   description = "S3 bucket for processed files"
#   type        = string
#   default     = "suresh-sports-processed-bucket"
# }

# variable "logs_bucket" {
#   description = "S3 bucket for logs"
#   type        = string
#   default     = "suresh-sports-logs-bucket"
# }