import sys
from pathlib import Path

# Allow importing etl_pipeline.py from de-week4/
sys.path.append(str(Path(__file__).resolve().parents[1]))
from etl_pipeline import transform


def test_transform_valid_and_delayed_departure():
    sample_payload = {
        "data": {
            "stopPlace": {
                "name": "Oslo S",
                "estimatedCalls": [
                    {
                        "realtime": True,
                        "aimedDepartureTime": "2026-12-16T10:00:00+01:00",
                        "expectedDepartureTime": "2026-12-16T10:03:30+01:00",
                        "destinationDisplay": {"frontText": "Drammen"},
                        "serviceJourney": {
                            "journeyPattern": {
                                "line": {"publicCode": "R13", "name": "Drammen - Dal"}
                            }
                        },
                    }
                ],
            }
        }
    }

    df = transform(sample_payload, stop_id="NSR:StopPlace:337")

    assert len(df) == 1
    assert df.loc[0, "station_name"] == "Oslo S"
    assert df.loc[0, "line_code"] == "R13"
    assert df.loc[0, "departure_delay_minutes"] == 3.5
    assert df.loc[0, "departure_key"] == "NSR:StopPlace:337_R13_20261216T090000Z"


def test_transform_handles_nulls_and_missing_expected_time():
    messy_payload = {
        "data": {
            "stopPlace": {
                "name": "Oslo S",
                "estimatedCalls": [
                    {
                        "realtime": False,
                        "aimedDepartureTime": "2026-12-16T11:00:00+01:00",
                        "expectedDepartureTime": None,
                        "destinationDisplay": None,
                        "serviceJourney": None,
                    },
                    {
                        # Corrupt record missing aimedDepartureTime -> should be skipped
                        "realtime": False,
                        "aimedDepartureTime": None,
                        "expectedDepartureTime": None,
                    },
                ],
            }
        }
    }

    df = transform(messy_payload, stop_id="NSR:StopPlace:337")

    assert len(df) == 1
    assert df.loc[0, "line_code"] == "Unknown Line Code"
    assert df.loc[0, "destination"] == "Unknown Destination"
    assert df.loc[0, "departure_delay_minutes"] == 0.0
