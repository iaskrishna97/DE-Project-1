import os
import requests
import boto3
from datetime import datetime
import time
from botocore.exceptions import ClientError

# Config
GITHUB_RAW_URL = "https://github.com/iaskrishna97/ecommerce-data-sets/blob/main/customers.csv"
BUCKET = os.getenv("BUCKET_NAME", "bronze")

s3 = boto3.client(
    "s3",
    endpoint_url=os.getenv("MINIO_ENDPOINT"),
    aws_access_key_id=os.getenv("MINIO_ACCESS_KEY"),
    aws_secret_access_key=os.getenv("MINIO_SECRET_KEY"),
)

def fetch_github_data(url):
    resp = requests.get(url)
    resp.raise_for_status()
    return resp.content

def upload_to_minio(data: bytes, key: str, retries=5):
    for attempt in range(1, retries + 1):
        try:
            s3.put_object(Bucket=BUCKET, Key=key, Body=data)
            print("Upload successful")
            return
        except ClientError as e:
            print(f"Attempt {attempt} failed: {e}")
            time.sleep(3)

    raise RuntimeError("Failed to upload after retries")


if __name__ == "__main__":
    today = datetime.utcnow().strftime("%Y-%m-%d")

    data = fetch_github_data(GITHUB_RAW_URL)

    object_key = f"bronze/github/sample/{today}/sample.csv"
    upload_to_minio(data, object_key)

    print(f"Uploaded to MinIO → {object_key}")
