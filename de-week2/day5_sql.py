import duckdb

# Lookup table for Oslo S operators (intentionally incomplete to test LEFT JOIN + COALESCE)
duckdb.sql("""--sql
CREATE OR REPLACE TABLE operator_lookup (
    line_code VARCHAR,
    operator_name VARCHAR
);

INSERT INTO operator_lookup VALUES
    ('L1', 'Vy'),
    ('L2', 'Vy'),
    ('R12', 'Vy'),
    ('R13', 'Vy'),
    ('R14', 'Vy'),
    ('RE10', 'Vy'),
    ('RE11', 'Vy'),
    ('FLY1', 'Flytoget'),
    ('FLY2', 'Flytoget'),
    ('F5', 'Go-Ahead Nordic');
""")

query = """--sql
-- Layer 1: Clean raw CSV columns (Staging) to standardizes column names and data types (TIMESTAMP and 0 defaults).
WITH staging_departures AS (
    SELECT 
        name AS station_name,
        line_code AS line,
        destination,
        CAST(aimed_departure_time AS TIMESTAMP) AS aimed_ts,
        COALESCE(departure_delay_minutes, 0) AS delay_mins
    FROM 'schedule_pipeline_output_oslos_3.csv'
),

-- Layer 2: Enrich with operator metadata and delay status (Intermediate). This safely joins external metadata without losing unmapped lines (LEFT JOIN + COALESCE), classifies records (CASE WHEN), and ranks rows within groups (ROW_NUMBER()). In the output: Notice how R21 (Moss/Stabekk) and RE20 (Halden) were not in operator_lookup, yet the query preserved them and cleanly labeled them 'Other Operator' instead of dropping them.
enriched_departures AS (
    SELECT 
        d.station_name,
        d.line,
        -- TODO 1: Use COALESCE to replace missing operator_name with 'Other Operator'
        COALESCE(o.operator_name, 'Other Operator') AS operator_name,
        d.destination,
        d.aimed_ts,
        d.delay_mins,
        -- TODO 2: Use CASE WHEN to label delay_mins <= 0 as 'On Time', else 'Delayed' (alias as 'status'). In the output: R13 (3.42 mins delay), L1 (1.4 mins), and L2 (0.27 mins) were accurately flagged as 'Delayed', while 0.0 rows were marked 'On Time'.
        CASE WHEN d.delay_mins <= 0 THEN 'On Time' ELSE 'Delayed' END AS status,
        -- TODO 3: Use ROW_NUMBER() partitioned by d.line and d.destination, 
        -- ordered by d.delay_mins DESC, d.aimed_ts ASC (alias as 'delay_rank')
        ROW_NUMBER() OVER (PARTITION BY d.line, d.destination ORDER BY d.delay_mins DESC, d.aimed_ts ASC) AS delay_rank
    FROM staging_departures d
    LEFT JOIN operator_lookup o 
        ON d.line = o.line_code
)

-- Layer 3: Final Report — Show ONLY the single most delayed train per line & destination. Uses WHERE delay_rank = 1—the classic SQL interview pattern for "find the top 1 record per group."
SELECT 
    station_name,
    operator_name,
    line,
    destination,
    aimed_ts AS worst_departure_time,
    -- Optional TODO 5: Round delay_mins to 2 decimal places (alias as 'max_delay_mins') for cleaner display. In the output: R13 (3.4166666666666665)was rounded to 3.42
    ROUND(delay_mins, 2) AS max_delay_mins,
    status
FROM enriched_departures
-- TODO 4: Filter so only rows where delay_rank = 1 are returned. Combined with TODO 3 above, in the output: Every (line, destination) pair appears exactly once (17 unique route directions), showing its single highest delay and breaking ties cleanly by earliest departure time.
WHERE delay_rank = 1
ORDER BY max_delay_mins DESC, line ASC;
"""

duckdb.sql(query).show()

# OPTIONAL TODO 6: Use duckdb.sql(query).df() to return the final report as a Pandas DataFrame (instead of just printing to console). In the output: The DataFrame should have 17 rows and 6 columns, with the same data as the console output.
# Then export the dataframe to a CSV file named 'station_performance_final_report.csv' using df.to_csv('station_performance_final_report.csv', index=False). In the output: The CSV should have 17 rows and 6 columns, with the same data as the console output.
df = duckdb.sql(query).df()
df.to_csv(
    f"{df['station_name'].iloc[0].lower().replace(' ', '_')}_station_performance_final_report.csv",
    index=False,
)
