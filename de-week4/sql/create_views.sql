CREATE OR REPLACE VIEW vw_clean_departures AS
WITH ranked_departures AS (
    SELECT
        departure_key
        ,stop_id
        ,station_name
        ,line_code
        ,line_name
        ,destination
        ,is_realtime
        ,aimed_departure_time
        ,expected_departure_time
        ,departure_delay_minutes
        ,CASE
            WHEN departure_delay_minutes <= 0 THEN 'On Time'
            WHEN departure_delay_minutes <= 3 THEN 'Minor Delay'
            ELSE 'Major Delay'
        END AS delay_status
        ,ingested_at
        ,ROW_NUMBER() OVER (
            PARTITION BY
                departure_key
            ORDER BY
                ingested_at DESC
) AS row_num
        FROM
            live_departures
    )