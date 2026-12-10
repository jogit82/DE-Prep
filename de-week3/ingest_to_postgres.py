import os

import pandas as pd
from sqlalchemy import create_engine

# Read configuration from environment variables (with defaults)
write_mode = os.getenv("WRITE_MODE", "replace").strip("'\"").strip().lower()
file_path = os.getenv("FILE_PATH", "oslo_departures_3.parquet")
df = pd.read_parquet(file_path)

# 1. Read the Parquet file (data types are already preserved!)
df = pd.read_parquet(file_path)
# oslo_departures_3.parquet is from schedule_pipeline_output_oslos_3.csv
# oslo_departures_4.parquet is from schedule_pipeline_output_oslos_4.csv
# oslo_departures_fresh.parquet is from fresh API call in day5_entur_fresh_data_to_parquet.py

# 2. Create connection engine: postgresql://user:password@host:port/database
engine = create_engine("postgresql://root:root@pgdatabase:5432/transit_db")

# 3. Create table and insert all rows (if_exists='replace' overwrites safely).
# df.to_sql(name="oslo_departures", con=engine, if_exists="replace", index=False)

# WHAT IF THE SCHEMA CHANGES? (e.g. new columns added in the Parquet file)
# SCENARIO 1: If we need to alter table to add new columns, we can use if_exists='append' and write a simple SQL ALTER TABLE statement to add new columns. However, this is not recommended in production pipelines as it can lead to schema drift and downstream failures. For the sake of not using migration scripts (like Alembic), lets do it in CLI:
# docker exec -it norway-postgres psql -U root -d transit_db -c "ALTER TABLE oslo_departures ADD COLUMN IF NOT EXISTS mode VARCHAR;"
# df.to_sql(name="oslo_departures", con=engine, if_exists="append", index=False)

# SCENARIO 2:
# Explicitly enforce the target schema contract (In mature data warehouses (like Snowflake or BigQuery) where downstream dashboards or dbt models expect a strict, unchanging schema, ingestion scripts filter the incoming DataFrame to only approved columns before inserting). Reindex keeps only expected columns (and fills missing ones with NaN/NULL safely instead of crashing)
expected_cols = [
    "name",
    "line_code",
    "line_name",
    "destination",
    "aimed_departure_time",
    "departure_delay_minutes",
]
df_clean = df.reindex(columns=expected_cols)
df_clean.to_sql(name="oslo_departures", con=engine, if_exists=write_mode, index=False)

print(
    f"Successfully {write_mode} {len(df)} rows from file {file_path} in PostgreSQL from inside Docker!"
)

# SCENARIO 3:
# Production Alternative: Staging Tables + MERGE / UPSERT
# In high-volume production pipelines, engineers rarely append directly into a final table. Instead, they:
# 1. Load the raw Parquet file into a temporary staging table (if_exists="replace" into stg_oslo_departures).
# 2. Run a SQL transformation (INSERT INTO oslo_departures ... SELECT ... FROM stg_oslo_departures) that explicitly maps columns, handles defaults (COALESCE(mode, 'unknown')), and prevents duplicate rows.

# PLANNED FUTURE PRACTICE: dlt (data load tool) — Automatic Schema Evolution
