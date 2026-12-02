import duckdb

query = """--sql
WITH base_schedule AS (
    SELECT 
        name AS station_name,
        line_code AS line,
        line_name AS name,
        destination,
        CAST(aimed_departure_time AS TIMESTAMP) AS aimed_ts,
        COALESCE(departure_delay_minutes, 0) AS delay_mins
    FROM 'schedule_pipeline_output_oslos_3.csv'
),

windowed_schedule AS (
    SELECT 
        station_name,
        line,
        name,
        destination,
        aimed_ts,
        delay_mins,
        
        -- TODO 1: Rank each departure by highest delay per line (1 = most delayed)
        -- Hint: ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ... DESC) AS delay_rank
        ROW_NUMBER() OVER (PARTITION BY line, destination ORDER BY delay_mins DESC, aimed_ts ASC) AS delay_rank,
        
        -- TODO 2: Grab the previous train's aimed_ts on the SAME line and destination
        -- Hint: LAG(aimed_ts) OVER (PARTITION BY line, destination ORDER BY aimed_ts) AS prev_train_ts
        LAG(aimed_ts) OVER (PARTITION BY line, destination ORDER BY aimed_ts) AS prev_train_ts
        
    FROM base_schedule
)

SELECT 
    line,
    destination,
    aimed_ts,
    delay_mins,
    delay_rank,
    -- Calculates minutes between consecutive trains on the same route
    COALESCE(
        CAST(DATE_DIFF('minute', prev_train_ts, aimed_ts) AS VARCHAR), 
        'no earlier train in snapshot'
        ) 
    AS mins_since_prev_train
FROM windowed_schedule
ORDER BY line, destination, aimed_ts;
"""
# tip: Keep the column as a pure integer/NULL while doing math or aggregations, and only convert it to display text like 'no earlier train in data' in the very final SELECT step).

duckdb.sql(query).show()
