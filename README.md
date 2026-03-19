🔷 Project Title

End-to-End Data Engineering Pipeline with Medallion Architecture (Docker + MinIO + PostgreSQL + Metabase)

🔷 Overview

This project demonstrates a production-style batch data pipeline using a hybrid local infrastructure.

It ingests raw data from GitHub, processes it through Bronze, Silver, and Gold layers, and exposes analytics-ready data via PostgreSQL and Metabase dashboards.

🔷 Architecture

(Add diagram image here)

GitHub → MinIO (Bronze) → Silver → Gold → PostgreSQL → Metabase
🔷 Tech Stack

Python

Docker & Docker Compose

MinIO (S3 Data Lake)

PostgreSQL (Data Warehouse)

Metabase (BI Tool)

Pandas (Transformation)

GitHub (Data Source + Version Control)

🔷 Data Pipeline Stages
🟤 Bronze Layer (Raw Data)

Ingested data from GitHub

Stored as CSV in MinIO

No schema enforcement

⚪ Silver Layer (Cleaned Data)

Data validation applied

Handled:

Schema drift

Bad records

Missing values

Converted CSV → Parquet

🟡 Gold Layer (Business Data)

Aggregated datasets

Business-level metrics

Optimized for BI tools

🟢 Data Warehouse

Loaded Gold data into PostgreSQL

Structured tables for analytics

📊 BI Layer

Connected PostgreSQL to Metabase

Created dashboards for insights

🔷 Key Engineering Concepts Demonstrated

Medallion Architecture

Data Quality Handling

Schema Enforcement

Fault Tolerance (bad rows handling)

Containerized Pipelines

Data Lake → Data Warehouse flow

Batch Processing Design

🔷 Real-World Challenges Solved

Docker container startup dependency issues

MinIO readiness & retry logic

Schema drift & malformed CSV handling

Data inconsistencies across ingestion layers

Infrastructure debugging (volumes, container naming)

🔷 How to Run
docker compose up --build

Access:

MinIO: http://localhost:9001

Metabase: http://localhost:3000

🔷 Screenshots

(Add all screenshots here)

🔷 Future Improvements

Add Apache Airflow (Orchestration)

Add PySpark (Scalability)

Add AWS S3 (Cloud migration)

CI/CD with GitHub Actions