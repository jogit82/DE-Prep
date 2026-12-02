import duckdb

# 1. Create a realistic raw EV charger log table (includes duplicate API polls!)
duckdb.sql("""--sql
CREATE OR REPLACE TABLE raw_ev_charger_logs (
    event_id VARCHAR,
    station_id VARCHAR,
    charger_id VARCHAR,
    operator VARCHAR,
    status VARCHAR,
    event_time TIMESTAMP,
    ingested_at TIMESTAMP
);

INSERT INTO raw_ev_charger_logs VALUES
    -- Station 1: Kløfta E6 (includes duplicate event_id 'E101' ingested twice)
    ('E101', 'NO-KLO-01', 'C1', 'Recharge', 'Available', '2026-12-02 08:00:00', '2026-12-02 08:01:00'),
    ('E101', 'NO-KLO-01', 'C1', 'Recharge', 'Available', '2026-12-02 08:00:00', '2026-12-02 08:05:00'),
    ('E102', 'NO-KLO-01', 'C1', 'Recharge', 'Charging',  '2026-12-02 08:25:00', '2026-12-02 08:26:00'),
    ('E103', 'NO-KLO-01', 'C1', 'Recharge', 'Available', '2026-12-02 09:10:00', '2026-12-02 09:11:00'),
    ('E104', 'NO-KLO-01', 'C2', 'Recharge', 'Faulted',   '2026-12-02 08:15:00', '2026-12-02 08:16:00'),
    ('E105', 'NO-KLO-01', 'C2', 'Recharge', 'Available', '2026-12-02 10:00:00', '2026-12-02 10:01:00'),

    -- Station 2: Oslo S (includes duplicate event_id 'E202')
    ('E201', 'NO-OSL-02', 'C1', 'Mer',      'Charging',  '2026-12-02 07:30:00', '2026-12-02 07:31:00'),
    ('E202', 'NO-OSL-02', 'C1', 'Mer',      'Available', '2026-12-02 08:15:00', '2026-12-02 08:16:00'),
    ('E202', 'NO-OSL-02', 'C1', 'Mer',      'Available', '2026-12-02 08:15:00', '2026-12-02 08:20:00'),
    ('E203', 'NO-OSL-02', 'C1', 'Mer',      'Charging',  '2026-12-02 09:00:00', '2026-12-02 09:01:00'),
    ('E204', 'NO-OSL-02', 'C1', 'Mer',      'Available', '2026-12-02 09:50:00', '2026-12-02 09:51:00');
""")

query = """--sql
-- Layer 1: Deduplicate raw logs by keeping the LATEST ingested_at per event_id
WITH ranked_events AS (
    SELECT 
        *,
        -- TODO 1: Assign ROW_NUMBER() partitioned by event_id, ordered by ingested_at DESC (alias as 'rn')
        ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY ingested_at DESC) AS rn
    FROM raw_ev_charger_logs
),

deduplicated_events AS (
    SELECT * 
    FROM ranked_events
    -- TODO 2: Keep only the single latest row per event_id. Deduplication (ROW_NUMBER() + WHERE rn = 1): Partitioning by event_id and ordering by ingested_at DESC cleanly removed the duplicate polls for E101 and E202 before any time calculations happened.
    WHERE rn = 1
),

-- Layer 2: Look back at the previous event for the SAME station_id and charger_id. This is a classic SQL interview pattern for "find the previous row in a sorted table" using LAG(). Partitioning by (station_id, charger_id) and ordering by event_time ensured each physical charger's timeline stayed isolated, producing the exact 4 sessions (105 mins Faulted on NO-KLO-01 C2, plus 50, 45, and 45 mins Charging).
state_transitions AS (
    SELECT 
        station_id,
        charger_id,
        operator,
        status AS current_status,
        event_time AS current_time,
        -- TODO 3: Use LAG(status) partitioned by station_id, charger_id ordered by event_time (alias as 'prev_status'). LAG() looks backward at the previous row in your sorted table and copies a value from that previous row onto your current row—without collapsing or grouping your rows.
        LAG(status, 1) OVER (PARTITION BY station_id, charger_id ORDER BY event_time) AS prev_status,
        -- TODO 4: Use LAG(event_time) partitioned by station_id, charger_id ordered by event_time (alias as 'prev_time')
        LAG(event_time, 1) OVER (PARTITION BY station_id, charger_id ORDER BY event_time) AS prev_time
    FROM deduplicated_events
)

-- Layer 3: Calculate how long each Charging or Faulted session lasted (when status switches back to 'Available')
SELECT 
    operator,
    station_id,
    charger_id,
    prev_status AS session_type,
    prev_time AS started_at,
    current_time AS ended_at,
    DATE_DIFF('minute', prev_time, current_time) AS duration_minutes
FROM state_transitions
WHERE current_status = 'Available'
  AND prev_status IN ('Charging', 'Faulted')
ORDER BY duration_minutes DESC;
"""

duckdb.sql(query).show()

# Using to_csv to export data. Caveat: When your dataset grows from 10 rows to 10 million rows, calling .df().to_csv() pulls all 10 million rows into Python RAM via pandas. Using COPY (...) TO streams the data directly from DuckDB's C++ engine to your hard drive in seconds using almost zero memory.
df = duckdb.sql(query).df()
df.to_csv(
    "norwegian_ev_charging_station_reliability_report_using_duckdb.csv",
    index=False,
)

# or using DuckDB built in helper to stream (using much less memory)
export_query = """--sql
COPY (
    WITH ranked_events AS (
        SELECT 
            *,
            ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY ingested_at DESC) AS rn
        FROM raw_ev_charger_logs
    )
    SELECT event_id, station_id, operator, status, event_time
    FROM ranked_events
    WHERE rn = 1
) TO 'ev_report.csv' (HEADER, DELIMITER ',');
"""
duckdb.sql(export_query)

# or practice using Parquet format for better performance and compression
# Option 1: using pyarrow
import pandas as pd

df = pd.read_csv("norwegian_ev_charging_station_reliability_report_using_duckdb.csv")
df["started_at"] = pd.to_datetime(df["started_at"])
df["ended_at"] = pd.to_datetime(df["ended_at"])
df.to_parquet("norwegian_ev_charging_station_reliability_report.parquet", index=False)
print("Saved to norwegian_ev_charging_station_reliability_report.parquet!")
df_from_parquet = pd.read_parquet(
    "norwegian_ev_charging_station_reliability_report.parquet"
)
print("\nData types preserved inside Parquet:")
print(df_from_parquet.dtypes)
print("\nFirst 5 rows:")
print(df_from_parquet.head())
# Option 2: using DuckDB's built-in COPY command
duckdb.sql("""--sql
COPY (
    SELECT 
        operator,
        station_id,
        charger_id,
        status,
        event_time
    FROM raw_ev_charger_logs
) TO 'raw_ev_charger_logs.parquet';
""")
print("\nData types preserved inside Parquet (using DuckDB):")
duckdb.sql("""--sql
SELECT * FROM 'raw_ev_charger_logs.parquet' LIMIT 5;
""").show()
