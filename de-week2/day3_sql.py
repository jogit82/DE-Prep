import duckdb

query = """--sql
-- Step 1: Clean raw columns and handle NULLs (Staging layer)
WITH cleaned_schedule AS (
    SELECT 
        line_code,
        destination,
        COALESCE(departure_delay_minutes, 0) AS delay_mins
    FROM 'schedule_pipeline_output_oslos_1.csv'
),

-- Step 2: Categorize delays and route direction using CASE WHEN (Intermediate layer)
enriched_schedule AS (
    SELECT 
        line_code,
        destination,
        delay_mins,
        CASE 
            WHEN delay_mins <= 0 THEN 'On Time'
            WHEN delay_mins <= 3 THEN 'Minor Delay'
            ELSE 'Major Delay'
        END AS delay_status,
        CASE 
            WHEN destination IN ('Drammen', 'Kongsberg', 'Oslo S', 'Asker') THEN 'Southbound (Toward Oslo)'
            ELSE 'Northbound / Other'
        END AS direction
    FROM cleaned_schedule
)

-- Step 3: Final aggregation (Mart layer)
SELECT 
    direction,
    delay_status,
    COUNT(*) AS total_trains,
    ROUND(AVG(delay_mins), 2) AS avg_delay
FROM enriched_schedule
GROUP BY direction, delay_status
ORDER BY direction, total_trains DESC;
"""

duckdb.sql(query).show()
