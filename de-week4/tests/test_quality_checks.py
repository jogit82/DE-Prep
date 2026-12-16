import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.append(str(Path(__file__).resolve().parents[1]))
from quality_checks import run_quality_checks


# @patch("quality_checks.create_engine"): Replaces SQLAlchemy's real database engine inside quality_checks.py with a fake MagicMock object so no live Postgres database is needed.
@patch("quality_checks.create_engine")
def test_run_quality_checks_fails_on_empty_view(mock_create_engine):
    mock_conn = MagicMock()
    # mock_conn.execute.return_value.scalar.return_value = 0: Simulates SELECT COUNT(*) FROM vw_clean_departures; returning 0 rows.
    mock_conn.execute.return_value.scalar.return_value = 0

    mock_engine = MagicMock()
    mock_engine.connect.return_value.__enter__.return_value = mock_conn
    mock_create_engine.return_value = mock_engine

    # pytest.raises(AssertionError, ...): Confirms your quality gate catches the 0 count and stops the pipeline with the expected error message.
    with pytest.raises(AssertionError, match="vw_clean_departures is empty!"):
        run_quality_checks("postgresql+psycopg://user:pass@localhost:5432/test_db")

    # mock_engine.dispose.assert_called_once(): Verifies your finally: block always closes the database engine cleanly even when a check fails.
    mock_engine.dispose.assert_called_once()
