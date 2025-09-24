provider "aws" {
  region = var.aws_region
}

# S3 Buckets
resource "aws_s3_bucket" "metadata_bucket" {
  bucket = var.s3_bucket_metadata
}

resource "aws_s3_bucket" "videos_bucket" {
  bucket = var.s3_bucket_videos
}

resource "aws_s3_bucket" "logs_bucket" {
  bucket = var.s3_bucket_logs
}


