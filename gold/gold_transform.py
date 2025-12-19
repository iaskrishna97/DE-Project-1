import os
import io
import boto3
import pandas as pd
from datetime import datetime
from botocore.exceptions import ClientError

s3 = boto3.client(
    "s3",
    endpoint_url=os.getenv("MINIO_ENDPOINT"),
    aws_access_key_id=os.getenv("MINIO_ACCESS_KEY"),
    aws_secret_access_key=os.getenv("MINIO_SECRET_KEY"),
)

def ensure_bucket(bucket):
    try:
        s3.head_bucket(Bucket=bucket)
    except ClientError:
        print(f"Bucket {bucket} not found. Creating it.")
        s3.create_bucket(Bucket=bucket)


SILVER_BUCKET = os.getenv("SILVER_BUCKET")
GOLD_BUCKET = os.getenv("GOLD_BUCKET")

def get_latest_silver_object(prefix):
    objects = s3.list_objects_v2(Bucket=SILVER_BUCKET, Prefix=prefix)
    if "Contents" not in objects:
        raise RuntimeError("No silver data found")
    return sorted(objects["Contents"], key=lambda x: x["LastModified"])[-1]["Key"]

def read_parquet(bucket, key):
    obj = s3.get_object(Bucket=bucket, Key=key)
    return pd.read_parquet(io.BytesIO(obj["Body"].read()))

def build_gold(df):
    metrics = {
        "total_rows": len(df),
        "duplicate_rows": df.duplicated().sum(),
    }

    # Null percentage per column
    for col in df.columns:
        metrics[f"null_pct_{col}"] = round(
            df[col].isna().mean() * 100, 2
        )

    # Data freshness
    if "created_at" in df.columns:
        metrics["latest_record_ts"] = df["created_at"].max()

    return pd.DataFrame([metrics])

def write_gold(df, bucket, key):
    buffer = io.BytesIO()
    df.to_parquet(buffer, index=False)
    buffer.seek(0)
    s3.put_object(Bucket=bucket, Key=key, Body=buffer.getvalue())

if __name__ == "__main__":
    today = datetime.utcnow().strftime("%Y-%m-%d")

    silver_key = get_latest_silver_object("silver/github/sample/")
    silver_df = read_parquet(SILVER_BUCKET, silver_key)

    gold_df = build_gold(silver_df)

    ensure_bucket(GOLD_BUCKET)

    gold_key = f"gold/github/sample/{today}/metrics.parquet"
    write_gold(gold_df, GOLD_BUCKET, gold_key)


    print(f"Gold data written → {gold_key}")
