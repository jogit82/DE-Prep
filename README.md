# Data Engineering Prep (`DE_Prep`)

A 4-week, hands-on data engineering portfolio project focused on building resilient ETL pipelines, relational data models, automated post-load SQL quality gates, and continuous integration workflows using real-time Norwegian public transit data (**Entur GraphQL API**).

---

## Architecture Overview

The end-to-end pipeline extracts live departure telemetry for Norwegian transit stops, standardizes and cleans nested payloads with Pandas, archives raw snapshots to Parquet, loads structured records into PostgreSQL, and enforces automated post-load SQL assertions before marking a run successful.

```mermaid
flowchart LR
    A[Entur GraphQL API] --> B[Extract<br/>Python Requests]
    B --> C[Transform<br/>Pandas Cleaning & Delay Calc]
    C --> D[(Parquet Archive<br/>Local Snapshots)]
    C --> E[(PostgreSQL<br/>live_departures)]
    E --> F{Post-Load SQL<br/>Quality Gate}
    F -->|All Checks Pass| G([Pipeline Success])
    F -->|Assertion Fails| H([Halt & Raise Error])
```

## Weekly Progression (Weeks 1–4)


Week 1: API Ingestion & Local Exploration

- Querying the Entur GraphQL API, parsing nested JSON responses, and exploring transit telemetry locally with Python / DuckDB

Week 2: Data Transformation & Parquet Archiving

- Standardizing timestamps with Pandas, calculating departure delays, handling missing line codes, and writing timestamped Parquet snapshots

Week 3: PostgreSQL Modeling & Analytical Views

- Running PostgreSQL in Docker, loading structured tables via SQLAlchemy, and building deduplicated SQL views (vw_clean_departures)]

Week 4: Automated Testing, SQL Quality Gates & CI

- Post-Load SQL Quality Gates (quality_checks.py): Chained automated SQL assertions directly after the database load step to validate vw_clean_departures for non-empty row counts, departure_key uniqueness, and zero NULL timestamps or delay metrics.
- Unit & Mock Testing (pytest): Built unit tests for Pandas transformation edge cases (test_transform.py) and mocked SQLAlchemy database connections (test_quality_checks.py) to verify quality gate failure paths without requiring a live database.
- Continuous Integration (GitHub Actions): Configured .github/workflows/ci.yml to automatically install pinned dependencies from de-week4/requirements.txt and execute the pytest suite on every push and pull request to main.

## Repository Structure

```text
DE_Prep/
├── .github/
│   └── workflows/
│       └── ci.yml                  # Automated pytest workflow on push & PR
├── de-week1/                       # API ingestion & initial exploration
├── de-week2/                       # Pandas transformations & Parquet storage
├── de-week3/                       # PostgreSQL schema, Docker setup & SQL views
├── de-week4/
│   ├── data/                       # Timestamped Parquet archives (gitignored)
│   ├── tests/
│   │   ├── test_transform.py       # Unit tests for null handling & delay calculations
│   │   └── test_quality_checks.py  # Mocked tests for SQL quality gate failure paths
│   ├── etl_pipeline.py             # End-to-end Extract, Transform, Load & Validate script
│   ├── quality_checks.py           # Post-load SQL assertions against vw_clean_departures
│   └── requirements.txt            # Pinned Python dependencies
└── README.md


## Getting Started

1. Prerequisites

  - Python 3.12+
  - Docker & Docker Compose (for running local PostgreSQL)

2. Environment Setup

Create and activate the virtual environment inside de-week4, then install the pinned dependencies:
```bash
python3 -m venv de-week4/venv
source de-week4/venv/bin/activate
pip install -r de-week4/requirements.txt
```

3. Configuration

The pipeline reads runtime configuration from environment variables with safe local defaults:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `STOP_ID` | `NSR:StopPlace:337` | Target Entur stop identifier |
| `TARGET_TABLE` | `live_departures` | Destination PostgreSQL table |
| `POSTGRES_USER` | `root` | Database username |
| `POSTGRES_PASSWORD` | `root` | Database password |
| `POSTGRES_HOST` | `localhost` | Database host |
| `POSTGRES_PORT` | `5432` | Database port |
| `POSTGRES_DB` | `transit_db` | Target database name |



4. Running Tests & Pipeline

Run the automated test suite (from repository root):
```bash
pytest -v
```
Run the end-to-end ETL pipeline and post-load quality checks:
```bash
cd de-week4
python etl_pipeline.py
```

## Completed Milestones

- [x] **Week 1:** Entur GraphQL API ingestion & local data exploration
- [x] **Week 2:** Pandas data cleaning, delay calculations & Parquet archiving
- [x] **Week 3:** PostgreSQL persistence & analytical SQL views (`vw_clean_departures`)
- [x] **Week 4:** Automated `pytest` suite, post-load SQL quality gates & GitHub Actions CI


# Summary
 My interests is in environmental pollution, marine and wildlife data engineering. Focus on mastering core data engineering fundamentals first (this repo), then familiarize with spatial-temporal data tools and domain-specific portfolio projects (a different repo)
- Contents:
  - Exercises to prepare for data engineering online class starting in January 2027.
  - Sharing some reads about climate change
- Index:
  - [Weekly summary (4 weeks total)](#weekly-summary)
  - [Daily tasks for each week](#daily-tasks)
  - [Read about data science and climate change](#data-science-and-climate-change)

# Weekly summary
### Week 1	JavaScript-to-Python Translation	(Completed)
- Write a clean Python script that fetches JSON from a Norwegian API and saves it to a CSV.
- Data: Entur.NO's GraphQL, MET.NO's API
- Tools used: Python (Packages: Requests, CSV, Pandas)
- Week 1 created CSV files ('schedule_pipeline_output_[station name + sequence].csv').
### Week 2	SQL & Relational Thinking (Completed)
- Created Parquet files from Week 1's CSV files.
- Solve 15 intermediate SQL challenges (JOINs, GROUP BY, CTEs, and Window Functions like LAG and ROW_NUMBER).
- Deduplicated data and generated performace reports
- Learn about Parquet file vs CSV and how to save/read them, what is the memory cost?
- Tools: SQLBolt
### Week 3	Docker & Command Line Basics	(Completed)
- Load Parquet files in Week 2 to the PostgreSQL db
- Run a local PostgreSQL database inside a Docker container and connect to it via Python.
- Write a Dockerfile so the Entur ingestion script runs inside Docker too.
### Week 4	Mini-Pipeline & Setup	(In progress)
- Combine Weeks 1–3 into one GitHub repo and complete environment setup.
  - End-to-end Extract -> Transform -> Load (ETL) pipeline
  - ELT transformations and Data Quality Engineering inside PostgreSQL.
  - Automated unit testing (pytest)

# Daily tasks
### Week 1 - Day 1
- [day1](de-week1/day1.py)
- Setup & Core Syntax: Create a virtual environment and write a basic loop script.
- pip, venv, looping
### Week 1 - Day 2
- [day2.py](de-week1/day2.py)
- Lists & Dictionaries: Transform a list of JSON-like records using list comprehensions.
- JSON to Python list
### Week 1 - Day 3
- [day3.py](de-week1/day3.py)
- Safe Dict Access & File I/O: Handle missing JSON keys safely and write rows to a CSV file.
- .get(), to_csv
### Week 1 - Day 4
- [day4.py](de-week1/day4.py), [day4_2.py](de-week1/day4_2.py), [day4_12h.py](de-week1/day4_12h.py), [day4_entur.py](de-week1/day4_entur.py)
- Fetching API and GraphQL Data: Pull live Norwegian weather data from the MET Norway API and Entur GraphQL.
- [Entur GraphQL (Journey PLanner)](https://developer.entur.no/apis/graphql/journey-planner), [MET.NO API](https://api.met.no/weatherapi/locationforecast/2.0/documentation/)
### Week 1 - Day 5
- [day5.py](de-week1/day5.py), [day5_metpd.py](de-week1/day5_metpd.py), [day5_entur.py](de-week1/day5_entur.py)
- Intro to pandas: Load the API response into a pandas DataFrame, filter, and export.
- pd data frames
### Week 2 - Day 1
- [day1_sql.py](de-week2/day1_sql.py)
- Filtering, Sorting & Aggregations: Complete SQLBolt Lessons 1–6 & group Kløfta departures by train line.
- [Online SQL practice platform(SQLBolt)](https://sqlbolt.com)
- duckdb
### Week 2 - Day 2
- [day2_sql.py](de-week2/day2_sql.py)
- Relational JOINs (INNER, LEFT, and Self-Joins)
- IS NULL, aggregate functions - Docs: [MySQL](https://dev.mysql.com/doc/refman/5.6/en/group-by-functions.html), [Postgres](http://www.postgresql.org/docs/9.4/static/functions-aggregate.html), [SQLite](http://www.sqlite.org/lang_aggfunc.html), [Microsoft SQL Server](https://msdn.microsoft.com/en-us/library/ms173454.aspx), order of execution
### Week 2 - Day 3
- [day3_sql.py](de-week2/day3_sql.py), [day3_leetcode1934.py](de-week2/day3_leetcode1934.py), [day3_leetcode1193.py](de-week2/day3_leetcode1193.py)
- Common dbt concepts: CTEs (WITH clauses) & CASE WHEN: Refactor nested subqueries into clean CTEs and categorize delay severity.
- Bonus practice 1: [Leetcode #1193] (https://leetcode.com/problems/monthly-transactions-i/description/?envType=study-plan-v2&envId=top-sql-50)
- Bonus practice 2: [Leetcode #1934](https://leetcode.com/problems/confirmation-rate/description/?envType=study-plan-v2&envId=top-sql-50)
### Week 2 - Day 4
- [day4_sql.py](de-week2/day4_sql.py)
- PARTITION BY (group by) and ORDER BY (sort)
### Week 2 - Day 5
- [day5_sql.py](de-week2/day5_sql.py), [day5_bonussql.py](de-week2/day5_bonussql.py)
- Combined knowledge from day 1 - day 4
- IRL, like dbt models, I build layered queries where each CTE handles one clear responsibility and produced '__station_name___station_performance_report.csv'
- On [day5_sql.py](de-week2/day5_sql.py), to generate a Station Performance Report:
  - Layer 1 (staging_departures): Standardizes column names and data types (TIMESTAMP and 0 defaults).
  - Layer 2 (enriched_departures): Safely joins external metadata without losing unmapped lines (LEFT JOIN + COALESCE), classifies records (CASE WHEN), and ranks rows within groups (ROW_NUMBER()).
  - Layer 3 (Final SELECT): Uses WHERE delay_rank = 1—the classic SQL interview pattern for "find the top 1 record per group.". Write to a csv file.
- On [day5_bonussql.py](de-week2/day5_bonussql.py), to generate a Norwegian EV Charging Station Reliability Report:
  - Layer 1: Deduplicate raw logs by keeping the LATEST ingested_at per event_id
  - Layer 2: Look back at the previous event for the SAME station_id and charger_id.
  - Layer 3: Calculate how long each Charging or Faulted session lasted (when status switches back to 'Available')
  - exported to these file formats:
    - [CSV 1 using DuckDB](de-week2/norwegian_ev_charging_station_reliability_report_using_duckdb.csv)
    - [Parquet 1 using DuckDB](de-week2/raw_ev_charger_logs.parquet)
    - [Parquet 2 using pyarrow](de-week2/norwegian_ev_charging_station_reliability_report.parquet)
### Week 3 - Day 1
- Revision on API calls and save in Parquet format
- Install Docker Desktop, learn basic terminal flags, and run a test container.
### Week 3 - Day 2
- Start a PostgreSQL container with a persistent volume and connect via terminal.
- Run PostgreSQL 16 in detached background mode (-d):
```bash 
docker run -d \
  --name norway-postgres \
  -e POSTGRES_USER=root \
  -e POSTGRES_PASSWORD=root \
  -e POSTGRES_DB=transit_db \
  -v $(pwd)/postgres_data:/var/lib/postgresql/data \
  -p 5432:5432 \
  postgres:16
  ```
- Verify it is running with docker ps, then connect directly to the database shell inside the container:
```bash 
  docker exec -it norway-postgres psql -U root -d transit_db
  ```
- Run \dt (lists tables—currently empty) and \q to quit.

### Week 3 - Day 3 
- [ingest_to_postgres.py](de-week3/ingest_to_postgres.py)
- Write a Python script using sqlalchemy to load a .parquet file into Postgres.
- Apparently sqlalchemy (as of 2.1.10) uses psycopg (this is V3) instead of psycopg2. Install v3:
- ```bash
  pip install "psycopg[binary]" sqlalchemy
  ```
- Notes about the challenges of schema evolution: 
  1. SQL ALTER TABLE - this is not recommended in production pipelines as it can lead to schema drift and downstream failures.
  2. Explicitly enforce the target schema contract (In mature data warehouses (like Snowflake or BigQuery) where downstream dashboards or dbt models expect a strict, unchanging schema, ingestion scripts filter the incoming DataFrame to only approved columns before inserting).
  3. Using staging tables - load parquet file in a temp table, then INSERT, but explicitly maps columns, handles defaults (COALESCE(mode, 'unknown')), and prevents duplicate rows.
  4. Future: We will practice using dlt (data load tool)  for automatic schema evolution
### Week 3 - Day 4
- Define PostgreSQL (pgdatabase) + pgAdmin (visual SQL GUI) in one [docker-compose.yaml](de-week3/docker-compose.yaml) file. A docker-compose.yaml file defines your infrastructure as code. 
- In this docker-compose, we are defining that both containers automatically join the same virtual network, meaning pgAdmin can talk to PostgreSQL directly by its service name (pgdatabase).
- Steps:
  1. Clean up de-week3 folder: 
  ```bash
  docker stop norway-postgres && docker rm norway-postgres   
  ```
    - ps -a afterward should return an empty list
  2. Create docker-compose.yaml:
  ```bash
  services:
  pgdatabase:
    image: postgres:16
    environment:
      - POSTGRES_USER=root
      - POSTGRES_PASSWORD=root
      - POSTGRES_DB=transit_db
    volumes:
      - ./postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  pgadmin:
    image: dpage/pgadmin4
    environment:
      - PGADMIN_DEFAULT_EMAIL=admin@admin.com
      - PGADMIN_DEFAULT_PASSWORD=root
    ports:
      - "8080:80"
    depends_on:
      - pgdatabase
  ```
  3. Start the stack:
  ```bash
  docker compose up -d
  ```
    - Output: 
      - Image dpage/pgadmin4: Pulled 
      - Network de-week3_default: Created
      - Container de-week3-pgdatabase-1: Started
      - Container de-week3-pgadmin-1: Started
  4. Verify both containers are running:
  ```bash
  docker ps
  ```
  5. Start using pgAdmin to manipulate Norway Transit DB.
    - Open pgAdmin: go to web browser, type in [http://localhost:8080](http://localhost:8080)
      1. Log in - Email: admin@admin.com, Password: root
      2. Register a Database Server:
        - In the left sidebar, right-click Servers -> Register -> Server...
        - General tab -> Name: Norway Transit DB
        - Connection tab -> Host name/address: pgdatabase (Remember: use pgdatabase so pgAdmin connects over the Docker virtual network, not localhost)
        - Port: 5432
        - Maintenance database: transit_db
        - Username: root
        - Password: root (check Save password)
        - Click Save.
      3. Query Your Table:
        - Expand Norway Transit DB -> Databases -> transit_db -> Schemas -> public -> Tables.
        - Right-click oslo_departures -> Query Tool, and run:
        ```bash
        SELECT line_code, COUNT(*) AS total_rows
        FROM oslo_departures
        GROUP BY line_code
        ORDER BY total_rows DESC;
        ```
        pgAdmin connect to pgdatabase and display the oslo_departures table
### Week 3 - Day 5 
1. Packaging Pipelines by writing a [Dockerfile](de-week3/Dockerfile) so the Entur ingestion script runs inside Docker too:
  - Defined a portable Linux environment (FROM python:3.11-slim), installed dependencies (pandas, pyarrow, sqlalchemy, psycopg[binary]), bundled your script and .parquet files into /app, and set ENTRYPOINT so the container runs the ingestion script automatically on startup.
2. Container-to-Container Networking: 
  - Connected my temporary worker container (oslo-ingest:v3) to my running PostgreSQL service (pgdatabase) across Docker's private bridge network (--network=de-week3_default), using Docker's internal DNS (pgdatabase) instead of localhost.
3. Runtime Parameterization (os.getenv + -e):
  - Instead of hardcoding one file or write behavior, I used environment variables (FILE_PATH and WRITE_MODE) to reuse the exact same image to load and append two separate days of Oslo S departures (40 total rows) into PostgreSQL.
4. Image Versioning & Layer Caching: 
  - I learned how Docker caches unchanged base layers across builds (v1 → v2 → v3) and how docker image prune cleans up untagged <none> images without touching named tags or database volumes.
5. Key clarifications and look-ups:
  - Database Data Survives Image Rebuilds: Your PostgreSQL rows live in a separate container (pgdatabase) backed by a persistent local volume (./postgres_data). Rebuilding or deleting your Python worker image never wipes your database tables.
  - docker run Flag Order Matters: Environment flags (-e KEY=VALUE) must always be placed before the image name (oslo-ingest:v3). Any flags placed after the image name are ignored by Docker's engine and passed to the container's ENTRYPOINT instead.
6. In real-life production situations 
  - Never Bake Data Files into Docker Images: In class exercises, COPY *.parquet . is convenient, but in production, code and data stay strictly separated. Production containers read data dynamically at runtime via mounted volumes (-v), live REST/GraphQL API calls, or cloud object storage (gs://... / s3://...) so you never rebuild a Docker image just to ingest new data.
  - Never Hardcode Credentials in Code or Dockerfiles: Hardcoding root:root inside ingest_to_postgres.py risks leaking passwords when pushing to GitHub. In production, the entire connection string (DB_URL) is injected securely at runtime via environment variables or a secrets manager.
  - Track Data Lineage (source_file / ingested_at): When appending multiple batches into a single table, production scripts tag each row with metadata (such as df["source_file"] = file_path and an ingestion timestamp) so engineers can audit where rows came from or cleanly delete and reload a single corrupted batch without wiping the table.
  - Guard Against Schema Drift: Because pandas.to_sql(..., if_exists="append") fails if an upstream API adds a new column (like mode), production pipelines either enforce a strict column contract (.reindex(columns=expected_cols)), use schema-evolving ingestion tools like dlt (data load tool), or load into a raw staging table before running SQL transformations.
### Week 4 - Day 1+2:
1. Day 1: Git stuff (.gitignore file)
2. Day 2 - End-to-end Extract -> Transform -> Load (ETL) pipeline:
  1. Production-Ready End-to-End ETL Pipeline (etl_pipeline.py)
    - Hardened extract(): Connected to https://entur.io for Oslo S rail platforms (NSR:StopPlace:337), pairing response.raise_for_status() (for HTTP 4xx/5xx failures) with explicit JSON payload checks (if "errors" in payload: and safe .get() traversal) so GraphQL errors fail fast and clearly.
    - Defensive transform():
	    - Used or {} chaining to survive literal null fields in nested JSON responses.
      - Cast timestamps to UTC with pd.to_datetime(..., utc=True, errors="coerce") so malformed dates become NaT and get filtered out rather than crashing the batch.
      - Generated a deterministic departure_key (stop_id + line_code + aimed_departure_time) plus an ingested_at timestamp to make downstream SQL deduplication idempotent.
    - Atomic load(): Archived typed Parquet snapshots (Path(...).parent.mkdir(...)), wrapped PostgreSQL inserts inside atomic transactions (with engine.begin() as conn:), enabled pool_pre_ping=True, and used multi-row batching (method="multi", chunksize=1000) with structured logging.
    - Modular Execution & GUI Inspection: Wrapped execution logic inside if \_\_name\_\_ == "\_\_main\_\_": (so functions can be imported safely for unit tests) and verified multi-batch ingestion in pgAdmin (http://localhost:8080).
### Week 4 - Day 3:
Transit Data Pipeline
1. Optimized Deduplication: Replaced the ROW_NUMBER() CTE in vw_clean_departures with PostgreSQL's faster DISTINCT ON (departure_key) while preserving the last_updated_at column alias.
2. Verified Data Quality: Ran quality_checks.py against the updated view, confirming all 44 deduplicated records pass row count, uniqueness, and non-null checks.

# Data science and climate change: 
My interests is in environmental pollution, marine and wildlife data engineering. Focus on mastering core data engineering fundamentals first (this repo), then familiarize with spatial-temporal data tools and domain-specific portfolio projects (a different repo)
- Tackling climate change with data science and AI (Published in 2023 by The Alan Turing Institute UK)
  - Link to the [white paper PDF](https://www.turing.ac.uk/sites/default/files/2023-03/turing_asg_whitepaper_climatechange_0.pdf)
  - Link to [The Alan Turing Institute UK] (https://www.turing.ac.uk)
- I came across an online publication site called "ProPublica". Their mission was stated as:
“To expose abuses of power and betrayals of the public trust by government, business, and other institutions, using the moral force of investigative journalism to spur reform through the sustained spotlighting of wrongdoing.”
  - To be honest, I was probably targeted by the algolrithm. The article that was presented to me by this site was about PFOS and PFAS (They fall under "Forever Chemicals" that will stay in the organism's body, forever). The article is about a whistleblower at 3M in the 90s (3M invented PFOS), she was tasked to find out if humans are affected by PFOS. The results were shocking (YES, PFOS is indeed in our blood) but she was not able to proceed with the kind of impact that could change the outcome. She was interviewed extensively in this article, together with her boss who had to take an early 'retirement' when she told him the results. 3M had already done this check in the 70s but kept it a secret because they want to proceed to produce this chemical. PFOS was and is still used to so many things in our daily life. One funny fact is that when they tested blood samples from a group of indegenious people living deep in the rural with no contact with the modern world, their blood does not contain PFOS. That was the sample she was looking for the whole time, as a controlled baseline of the study. The site contains an audio recording of the interview, it is 46 minutes long. Link to the [article with audio recording] (https://www.propublica.org/article/3m-forever-chemicals-pfas-pfos-inside-story)

