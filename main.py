import os
import json
import requests
import boto3
from datetime import datetime
import random
import time

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# AWS and API configuration
RAPIDAPI_KEY = "a14ada9ebcmsh88d4fefad739924p10c00cjsn4837c2a23855"
LEAGUE = os.getenv("LEAGUE")
S3_BUCKET_METADATA = os.getenv("S3_BUCKET_METADATA")
S3_BUCKET_VIDEOS = os.getenv("S3_BUCKET_VIDEOS")
S3_BUCKET_LOGS = os.getenv("S3_BUCKET_LOGS")
MEDIA_CONVERT_ROLE = os.getenv("MEDIA_CONVERT_ROLE_ARN")
AWS_REGION = os.getenv("AWS_REGION")

s3_client = boto3.client('s3', region_name=AWS_REGION)
mediaconvert_client = boto3.client('mediaconvert', region_name=AWS_REGION, endpoint_url=f"https://{AWS_REGION}.mediaconvert.amazonaws.com")
sns_client = boto3.client('sns', region_name=AWS_REGION) # Optional

def log_message(message):
 """Logs messages to a local file and uploads it to S3."""
 timestamp = datetime.now().isoformat()
 log_entry = f"[{timestamp}] {message}\n"
 print(log_entry, end="")
 
 log_filename = f"/tmp/pipeline_{datetime.now().strftime('%Y-%m-%d')}.log"
 with open(log_filename, "a") as f:
  f.write(log_entry)
  
 try:
  s3_client.upload_file(log_filename, S3_BUCKET_LOGS, f"logs/{datetime.now().strftime('%Y-%m-%d')}/pipeline.log")
 except Exception as e:
  print(f"Failed to upload log file to S3: {e}")

def fetch_highlights():
 """Fetches sports highlights from RapidAPI and saves to S3."""
 log_message("Starting to fetch highlights from RapidAPI...")
 url = f"https://api-sports.p.rapidapi.com/highlights/{LEAGUE}"
 headers = {
  "x-rapidapi-host": "api-sports.p.rapidapi.com",
  "x-rapidapi-key": RAPIDAPI_KEY
 }
 
 try:
  response = requests.get(url, headers=headers)
  response.raise_for_status() # Raise an HTTPError for bad responses (4xx or 5xx)
  highlights = response.json()
  
  date_str = datetime.now().strftime("%Y-%m-%d")
  s3_key = f"highlights/{LEAGUE}/{date_str}/highlights.json"
  
  s3_client.put_object(
   Bucket=S3_BUCKET_METADATA,
   Key=s3_key,
   Body=json.dumps(highlights)
  )
  log_message(f"Successfully saved API response to s3://{S3_BUCKET_METADATA}/{s3_key}")
  return highlights
 except requests.exceptions.RequestException as e:
  log_message(f"Failed to fetch highlights: {e}")
  return None
  
def download_video(highlights):
 """Downloads a random highlight video and uploads it to S3."""
 if not highlights or not highlights.get('highlights'):
  log_message("No highlights found to download.")
  return None

 random_highlight = random.choice(highlights['highlights'])
 video_url = random_highlight['video_url']
 video_name = os.path.basename(video_url)
 local_path = f"/tmp/{video_name}"
 
 log_message(f"Downloading video from {video_url}")
 try:
  video_response = requests.get(video_url, stream=True)
  video_response.raise_for_status()
  
  with open(local_path, 'wb') as f:
   for chunk in video_response.iter_content(chunk_size=8192):
    f.write(chunk)
    
  date_str = datetime.now().strftime("%Y-%m-%d")
  s3_key = f"incoming/{LEAGUE}/{date_str}/{video_name}"
  s3_client.upload_file(local_path, S3_BUCKET_VIDEOS, s3_key)
  
  log_message(f"Successfully uploaded video to s3://{S3_BUCKET_VIDEOS}/{s3_key}")
  return s3_key
 except requests.exceptions.RequestException as e:
  log_message(f"Failed to download video: {e}")
  return None
 except Exception as e:
  log_message(f"Failed to upload video to S3: {e}")
  return None

def submit_mediaconvert_job(input_s3_key):
 """Submits a transcoding job to AWS MediaConvert."""
 if not input_s3_key:
  log_message("No input video key provided for MediaConvert.")
  return None

 date_str = datetime.now().strftime("%Y-%m-%d")
 input_video_url = f"s3://{S3_BUCKET_VIDEOS}/{input_s3_key}"
 output_prefix = f"s3://{S3_BUCKET_VIDEOS}/processed/{LEAGUE}/{date_str}/"

 job_settings = {
  "Inputs": [
   {
    "AudioSelectors": {"Audio Selector 1": {"DefaultSelection": "DEFAULT"}},
    "VideoSelectors": {"Video Selector 1": {"ColorSpace": "FOLLOW"}},
    "FileInput": input_video_url
   }
  ],
  "OutputGroups": [
   {
    "Name": "File Group",
    "OutputGroupSettings": {
     "Type": "FILE_GROUP_SETTINGS",
     "FileGroupSettings": {"Destination": output_prefix}
    },
    "Outputs": [
     {
      "ContainerSettings": {"Container": "MP4"},
      "VideoDescription": {
       "Height": 720,
       "Width": 1280
      },
      "AudioDescriptions": [{"AudioSourceName": "Audio Selector 1"}]
     },
     {
      "ContainerSettings": {"Container": "MP4"},
      "VideoDescription": {
       "Height": 480,
       "Width": 854
      },
      "AudioDescriptions": [{"AudioSourceName": "Audio Selector 1"}]
     }
    ]
   }
  ]
 }
 
 try:
  response = mediaconvert_client.create_job(
   Role=MEDIA_CONVERT_ROLE,
   Settings=job_settings
  )
  job_id = response['Job']['Id']
  log_message(f"MediaConvert job submitted successfully with Job ID: {job_id}")
  return job_id
 except Exception as e:
  log_message(f"Failed to submit MediaConvert job: {e}")
  return None

def main():
 """Main orchestrator for the pipeline."""
 log_message("Starting the Sports Highlights Pipeline.")
 highlights_data = fetch_highlights()
 if highlights_data:
  video_s3_key = download_video(highlights_data)
  if video_s3_key:
   submit_mediaconvert_job(video_s3_key)
 log_message("Pipeline finished.")

if __name__ == "__main__":
 main()
