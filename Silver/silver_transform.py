import os
import io
import pandas as pd
import boto3
from datetime import datetime

s3 = boto3.client(
    "s3",
    endpoint_url=os.getenv("MINIO_ENDPOINT"),
    aws_access_key_id=os.getenv("MINIO_ACCESS_KEY"),
    aws_secret_access_key=os.getenv("MINIO_SECRET_KEY"),
)

BRONZE_BUCKET = os.getenv("BRONZE_BUCKET")
SILVER_BUCKET = os.getenv("SILVER_BUCKET")

def get_latest_bronze_object(prefix):
    objects = s3.list_objects_v2(Bucket=BRONZE_BUCKET, Prefix=prefix)
    if "Contents" not in objects:
        raise RuntimeError("No bronze data found")
    return sorted(objects["Contents"], key=lambda x: x["LastModified"])[-1]["Key"]

def read_csv_from_minio(bucket, key):
    obj = s3.get_object(Bucket=bucket, Key=key)
    return pd.read_csv(
    io.BytesIO(obj["Body"].read()),
    on_bad_lines="skip",      # skip malformed rows
    engine="python"           # more tolerant parser
)
def clean_data(df):
    df = df.drop_duplicates()
    df = df.dropna()
    return df

def write_parquet_to_minio(df, bucket, key):
    buffer = io.BytesIO()
    df.to_parquet(buffer, index=False)
    buffer.seek(0)
    s3.put_object(Bucket=bucket, Key=key, Body=buffer.getvalue())

if __name__ == "__main__":
    today = datetime.utcnow().strftime("%Y-%m-%d")

    bronze_key = get_latest_bronze_object("bronze/github/sample/")
    df = read_csv_from_minio(BRONZE_BUCKET, bronze_key)

    clean_df = clean_data(df)

    silver_key = f"silver/github/sample/{today}/sample.parquet"
    write_parquet_to_minio(clean_df, SILVER_BUCKET, silver_key)

    print(f"Silver data written → {silver_key}")
