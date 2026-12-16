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
```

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

# Data science and climate change: 

My interests is in environmental pollution, marine and wildlife data engineering. Focus on mastering core data engineering fundamentals first (this repo), then familiarize with spatial-temporal data tools and domain-specific portfolio projects (a different repo)

- Tackling climate change with data science and AI (Published in 2023 by The Alan Turing Institute UK)
  - Link to the [white paper PDF](https://www.turing.ac.uk/sites/default/files/2023-03/turing_asg_whitepaper_climatechange_0.pdf)
  - Link to [The Alan Turing Institute UK] (https://www.turing.ac.uk)
- I came across an online publication site called "ProPublica". Their mission was stated as:
“To expose abuses of power and betrayals of the public trust by government, business, and other institutions, using the moral force of investigative journalism to spur reform through the sustained spotlighting of wrongdoing.”
  - To be honest, I was probably targeted by the algolrithm. The article that was presented to me by this site was about PFOS and PFAS (They fall under "Forever Chemicals" that will stay in the organism's body, forever). The article is about a whistleblower at 3M in the 90s (3M invented PFOS), she was tasked to find out if humans are affected by PFOS. The results were shocking (YES, PFOS is indeed in our blood) but she was not able to proceed with the kind of impact that could change the outcome. She was interviewed extensively in this article, together with her boss who had to take an early 'retirement' when she told him the results. 3M had already done this check in the 70s but kept it a secret because they want to proceed to produce this chemical. PFOS was and is still used to so many things in our daily life. One funny fact is that when they tested blood samples from a group of indegenious people living deep in the rural with no contact with the modern world, their blood does not contain PFOS. That was the sample she was looking for the whole time, as a controlled baseline of the study. The site contains an audio recording of the interview, it is 46 minutes long. Link to the [article with audio recording] (https://www.propublica.org/article/3m-forever-chemicals-pfas-pfos-inside-story)

