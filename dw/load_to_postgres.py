import os
import io
import boto3
import pandas as pd
from sqlalchemy import create_engine
import time
from sqlalchemy.exc import OperationalError


# -------- MinIO --------
s3 = boto3.client(
    "s3",
    endpoint_url=os.getenv("MINIO_ENDPOINT"),
    aws_access_key_id=os.getenv("MINIO_ACCESS_KEY"),
    aws_secret_access_key=os.getenv("MINIO_SECRET_KEY"),
)

GOLD_BUCKET = os.getenv("GOLD_BUCKET")

# -------- Postgres --------
engine = create_engine(
    f"postgresql://{os.getenv('PG_USER')}:{os.getenv('PG_PASSWORD')}"
    f"@{os.getenv('PG_HOST')}:5432/{os.getenv('PG_DB')}"
)

def wait_for_postgres(engine, retries=10, delay=3):
    for attempt in range(1, retries + 1):
        try:
            with engine.connect() as conn:
                print("Postgres is ready")
                return
        except OperationalError:
            print(f"Waiting for Postgres... attempt {attempt}")
            time.sleep(delay)

    raise RuntimeError("Postgres not available after retries")


def get_latest_gold_object(prefix):
    objects = s3.list_objects_v2(Bucket=GOLD_BUCKET, Prefix=prefix)
    if "Contents" not in objects:
        raise RuntimeError("No gold data found")
    return sorted(objects["Contents"], key=lambda x: x["LastModified"])[-1]["Key"]

def read_gold_parquet(bucket, key):
    obj = s3.get_object(Bucket=bucket, Key=key)
    return pd.read_parquet(io.BytesIO(obj["Body"].read()))

def load_to_postgres(df, table):
    df.to_sql(
        table,
        engine,
        if_exists="replace",   # for now (snapshot style)
        index=False
    )

if __name__ == "__main__":
    gold_key = get_latest_gold_object("gold/github/sample/")
    df = read_gold_parquet(GOLD_BUCKET, gold_key)

    wait_for_postgres(engine)

    load_to_postgres(df, "gold_metrics")


    print("Gold data loaded into PostgreSQL table: gold_metrics")
