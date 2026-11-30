# --using duckdb - Write a query against a departures table (station, line, destination, delay_minutes) that finds the maximum delay and total train count per destination, showing only destinations with an average delay greater than 1.0 minute.
# -- SELECT destination, MAX(delay_minutes) AS max_delay, COUNT(*) AS train_count
# -- FROM departures
# -- GROUP BY destination
# -- HAVING AVG(delay_minutes) > 1.0;

import duckdb

query = """
SELECT name AS station, destination, MAX(departure_delay_minutes) AS max_delay, COUNT(*) AS train_count
FROM 'schedule_pipeline_output_klofta_3.csv'
GROUP BY name, destination
HAVING AVG(departure_delay_minutes) > 1.0
ORDER BY train_count DESC;
"""

duckdb.sql(query).show()
