import logging
import os
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import requests
from quality_checks import run_quality_checks
from sqlalchemy import create_engine

ENTUR_URL = "https://api.entur.io/journey-planner/v3/graphql"


def extract(stop_id: str, num_departures: int = 25) -> dict:
    headers = {
        "Content-Type": "application/json",
        "ET-Client-Name": os.getenv("ENTURE-CLIENT-NAME", "de-prep-oslo-pipe"),
    }
    query = f"""
    {{
        stopPlace(id: "{stop_id}") {{
            name
            estimatedCalls(timeRange: 7200, numberOfDepartures: {num_departures}) {{
                realtime
                aimedDepartureTime
                expectedDepartureTime
                destinationDisplay {{ frontText}}
                serviceJourney {{
                    journeyPattern {{ 
                        line {{ publicCode }}
                    }}
                }}
            }}
        }}
    }}
    """
    response = requests.post(
        ENTUR_URL, json={"query": query}, headers=headers, timeout=15
    )
    response.raise_for_status()
    # the following code is good practice to handle the case where the response is not valid JSON
    payload = response.json()
    if "errors" in payload:
        raise ValueError(f"GraphQL API returned errors: {payload['errors']}")
    if not payload.get("data", {}).get("stopPlace"):
        raise ValueError(f"No stopPlace found for stop_id='{stop_id}'")

    return payload


# Transform() is data quality gatekeeper. : it must be pure (no side effects like database calls), defensive against unexpected null values from external APIs, explicit about data types, and idempotent (producing deterministic keys so duplicate polls can be safely deduplicated later).
EXPECTED_COLUMNS = [
    "departure_key",
    "stop_id",
    "station_name",
    "line_code",
    "line_name",
    "destination",
    "is_realtime",
    "aimed_departure_time",
    "expected_departure_time",
    "departure_delay_minutes",
    "ingested_at",
]


def transform(payload: dict, stop_id: str) -> pd.DataFrame:
    """Convert raw Entur GraphQL payload into a typed, deduplication-ready DataFrame."""
    stop = payload.get("data", {}).get("stopPlace") or {}
    station_name = stop.get("name", "Unknown Station")
    calls = stop.get("estimatedCalls") or []

    if not calls:
        return pd.DataFrame(columns=EXPECTED_COLUMNS)

    ingested_at = datetime.now(UTC)
    rows = []

    for call in stop["estimatedCalls"]:
        # Safe traversal even when nested JSON fields are explicit nulls
        journey = call.get("serviceJourney") or {}
        pattern = journey.get("journeyPattern") or {}
        line = pattern.get("line") or {}
        dest = call.get("destinationDisplay") or {}
        line_code = line.get("publicCode") or "Unknown Line Code"
        # Fallback on Missing Real-Time Data (errors="coerce"). It tells pandas to replace any invalid, corrupted, or missing timestamp with NaT (Not a Time, the datetime equivalent of NaN/NULL) instead of crashing the entire Python script.
        # 1. errors="raise" (the default): Immediately crashes the script with a ParserError or ValueError if even one row has an unparseable timestamp.
        # 2. errors="coerce" (production standard): Converts valid timestamps normally (e.g., "2026-12-15T16:19:00+01:00" → UTC Timestamp), and turns any invalid value into NaT.
        # 3. Why we paired it with if pd.isna(aimed): continue: Because errors="coerce" turns bad rows into NaT instead of crashing, the very next line (pd.isna(aimed)) safely catches that NaT row and skips it—allowing the remaining 24 valid train departures to load into PostgreSQL uninterrupted.
        aimed = pd.to_datetime(
            call.get("aimedDepartureTime"), utc=True, errors="coerce"
        )
        expected = pd.to_datetime(
            call.get("expectedDepartureTime"), utc=True, errors="coerce"
        )

        # Skip corrupt records missing a scheduled departure time
        if pd.isna(aimed):
            continue

        # Fall back to aimed time if live expected time is unavailable
        if pd.isna(expected):
            expected = aimed

        delay_mins = round((expected - aimed).total_seconds() / 60, 2)
        # For idempotency (Because load() uses if_exists="append") - running the exact same pipeline multiple times with the same data produces the same clean final result without creating unmanageable duplicates.
        departure_key = f"{stop_id}_{line_code}_{aimed.strftime('%Y%m%dT%H%M%SZ')}"

        rows.append(
            {
                "departure_key": departure_key,
                "stop_id": stop_id,
                "station_name": station_name,
                "line_code": line_code,
                "line_name": line.get("name") or "Unknown Line",
                "destination": dest.get("frontText") or "Unknown Destination",
                "is_realtime": bool(call.get("realtime", False)),
                "aimed_departure_time": aimed,
                "expected_departure_time": expected,
                "departure_delay_minutes": float(delay_mins),
                "ingested_at": ingested_at,
            }
        )
    df = pd.DataFrame(rows, columns=EXPECTED_COLUMNS)
    return df


# load() must do more than blindly call .to_sql(): it should handle empty batches gracefully, use explicit transactions, batch large inserts (chunksize), and cleanly dispose of database connections so leaked sockets never exhaust PostgreSQL's connection pool.
# Some tools will be used: logging, pathlib
# replace print() with logging tool for extra info like severity levels and timestamps.
# __name__: Creates a named logger tied to the current Python file (__name__). If this project grows to multiple files (extract.py, transform.py, load.py), each file's logs automatically identify which module produced them.
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


def load(df: pd.DataFrame, table_name: str, db_url: str, parquet_path: str) -> int:
    """Archive DataFrame to Parquet and load into PostgreSQL inside an atomic transaction."""
    if df.empty:
        logger.warning(
            "DataFrame is empty. Skipping Parquet archive and database load."
        )
        return 0
    # 1. Ensure output directory exists and archive typed Parquet snapshot
    output_file = Path(parquet_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_file, index=False)
    logger.info("Archived %d rows to %s", len(df), output_file)
    # 2. Load into PostgreSQL within an atomic transaction
    engine = create_engine(db_url, pool_pre_ping=True)
    try:
        with engine.begin() as conn:
            df.to_sql(
                name=table_name,
                con=engine,
                if_exists="append",
                index=False,
                method="multi",
                chunksize=1000,
            )
        logger.info("Successfully loaded %d rows into '%s'.", len(df), table_name)
        return len(df)
    finally:
        engine.dispose()


if __name__ == "__main__":
    # 1. Read runtime config from env vars (with safe local defaults)
    stop_id = os.getenv("STOP_ID", "NSR:StopPlace:337")
    table_name = os.getenv("TARGET_TABLE", "live_departures")
    db_user = os.getenv("POSTGRES_USER", "root")
    db_pass = os.getenv("POSTGRES_PASSWORD", "root")
    db_host = os.getenv("POSTGRES_HOST", "localhost")
    db_port = os.getenv("POSTGRES_PORT", "5432")
    db_name = os.getenv("POSTGRES_DB", "transit_db")
    db_url = f"postgresql+psycopg://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
    # 2. Build a timestamped archive path inside a data/ subfolder
    stamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    parquet_file = f"data/departures_{stamp}.parquet"
    # 3. Execute Extract -> Transform -> Load -> Validate pipeline
    logger.info("Starting Entur ETL pipeline for stop_id=%s", stop_id)
    try:
        raw_data = extract(stop_id=stop_id)
        clean_df = transform(raw_data, stop_id=stop_id)
        rows_loaded = load(
            df=clean_df, table_name=table_name, db_url=db_url, parquet_path=parquet_file
        )
        run_quality_checks(db_url=db_url)
        logger.info("Pipeline finished successfully (%d rows loaded).", rows_loaded)
    except Exception as exc:
        logger.exception("Pipeline failed: %s", exc)
        raise
