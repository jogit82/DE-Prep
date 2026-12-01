# Practice avoiding the LEFT JOIN trap: adding WHERE s.municipality = 'Ullensaker' to the query above silently turns your LEFT JOIN into an INNER JOIN (dropping rows where s.municipality is NULL). Rewrite that filter properly inside the ON clause.
# Hint:
# - use DuckDB to create a small lookup table (dimension table)
# - run a real LEFT JOIN against your schedule_pipeline_output_klofta_3.csv
# - define a temporary line_metadata table in DuckDB—intentionally leaving out one or two train lines (like RE10 or L13) so I can test how LEFT JOIN handles NULL values:

import duckdb

# create a temporary line metadata table in DuckDB with line, operator and route_type
# insert data found on VY.NO website for the lines in the schedule_pipeline_output_klofta3.csv file. Intentionally missing one or two lines (like RE10 or L13) to test how LEFT JOIN handles NULL values.

(
    duckdb.sql("""--sql
CREATE OR REPLACE TABLE line_metadata (
    line VARCHAR,
    operator VARCHAR,
    municipality VARCHAR,
    route_type VARCHAR
);

INSERT INTO line_metadata VALUES
('FLY1', 'Flytoget', 'Drammen, Asker, Bærum, Oslo, Ullensaker', 'Airport Express'),
('FLY2', 'Flytoget', 'Bærum, Oslo, Ullensaker', 'Airport Express'),
('L1', 'Vy', 'Asker, Bærum, Oslo, Lørenskog, Lillestrøm', 'Regional'),
('RE10', 'Vy', 'Drammen, Asker, Bærum, Oslo, Lillestrøm, Ullensaker, Eidsvoll, Stange, Hamar, Ringsaker, Lillehammer', 'Regional'),
('R21', 'Vy', 'Oslo, Vestby, Moss', 'Regional'),
('RE10', 'Vy', 'Drammen, Asker, Bærum, Oslo, Lillestrøm, Ullensaker, Eidsvoll, Stange, Hamar, Ringsaker, Lillehammer', 'Regional'),
('R13', 'Vy', 'Drammen, Asker, Bærum, Oslo, Lillestrøm, Ullensaker, Eidsvoll', 'Regional'),
('', 'Snalltaget', 'Oslo, Fredrikstad, Sarpsborg, Halden', 'Regional'),
"""),
)

# LEFT JOIN
query = """--sql
SELECT 
    d.line_code,
    d.destination,
    d.line_name,
    m.operator,
    m.municipality,
    m.route_type,
    d.departure_delay_minutes
FROM 'schedule_pipeline_output_oslos_1.csv' d
LEFT JOIN line_metadata m 
    ON d.line_code = m.line
    AND m.operator = 'Vy'
"""
duckdb.sql(query).show()

# WHERE m.operator = 'Vy'
# The difference comes down to SQL's order of execution: ON runs while the tables are being joined, whereas WHERE runs after the join is already finished.
