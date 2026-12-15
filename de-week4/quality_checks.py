import logging
import os

from sqlalchemy import create_engine, text

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


def run_quality_checks(db_url: str) -> None:
    engine = create_engine(db_url, pool_pre_ping=True)
    checks = {
        "non_empty_view": {
            "query": "SELECT COUNT(*) FROM vw_clean_departures;",
            "assert_fn": lambda val: val > 0,
            "error_msg": "vw_clean_departures is empty!",
        },
        "unique_departure_keys": {
            "query": """
                SELECT COUNT(*) - COUNT(DISTINCT departure_key)
                FROM vw_clean_departures;
            """,
            "assert_fn": lambda val: val == 0,
            "error_msg": "Duplicat departure_key values found in vw_clean_departures!",
        },
        "no_null_timestamps": {
            "query": """
                SELECT COUNT(*)
                FROM vw_clean_departures
                WHERE aimed_departure_time IS NULL or departure_delay_minutes IS NULL
            """,
            "assert_fn": lambda val: val == 0,
            "error_msg": "NULL timestamps or delay values detected!",
        },
    }

    try:
        with engine.connect() as conn:
            for check_name, rule in checks.items():
                result = conn.execute(text(rule["query"])).scalar()
                if not rule["assert_fn"](result):
                    raise AssertionError(
                        f"Check '{check_name}' FAILED (got {result}): {rule['error_msg']}"
                    )
                logger.info("PASSED: %s (metric=%s)", check_name, result)
    finally:
        engine.dispose()


if __name__ == "__main__":
    db_user = os.getenv("POSTGRES_USER", "root")
    db_pass = os.getenv("POSTGRES_PASSWORD", "root")
    db_host = os.getenv("POSTGRES_HOST", "localhost")
    db_port = os.getenv("POSTGRES_PORT", "5432")
    db_name = os.getenv("POSTGRES_DB", "transit_db")

    db_url = f"postgresql+psycopg://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
    run_quality_checks(db_url)
