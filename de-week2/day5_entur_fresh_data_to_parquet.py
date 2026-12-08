import pandas as pd
import requests

url = "https://api.entur.io/journey-planner/v3/graphql"
headers = {"ET-Client-Name": "de-prep-student-enturapp"}
query = """
{
  stopPlace(id: "NSR:StopPlace:337") {
    name
    estimatedCalls(timeRange: 72000, numberOfDepartures: 25) {
      realtime
      aimedDepartureTime
      expectedDepartureTime
      destinationDisplay { frontText }
      serviceJourney {
        journeyPattern {
          line { publicCode name transportMode }
        }
      }
    }
  }
}
"""

data = requests.post(url, json={"query": query}, headers=headers)
print(f"Returned status code: {data.status_code}")
if data.status_code == 200:
    print(f"Returned status: {data.status_code}")
    json_data = data.json()
    stop = json_data["data"]["stopPlace"]

    records = []
    for c in stop["estimatedCalls"]:
        line = c.get("serviceJourney", {}).get("journeyPattern", {}).get("line", {})
        aimed = pd.to_datetime(c["aimedDepartureTime"])
        expected = pd.to_datetime(c["expectedDepartureTime"])
        records.append(
            {
                "name": stop["name"],
                "line_code": line.get("publicCode"),
                "line_name": line.get("name"),
                "mode": line.get("transportMode"),
                "destination": c.get("destinationDisplay", {}).get("frontText"),
                "aimed_departure_time": aimed,
                "departure_delay_minutes": round(
                    (expected - aimed).total_seconds() / 60, 2
                ),
            }
        )

    df = pd.DataFrame(records)
    df.to_parquet("oslo_departures_fresh.parquet", index=False)
    print(f"Saved {len(df)} live Oslo S departures to oslo_departures.parquet!")
else:
    print(f"Error! Returned status code {data.status_code}")
