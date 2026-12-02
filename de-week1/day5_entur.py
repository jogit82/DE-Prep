# Using the live Entur API for Kløfta stasjon (NSR:StopPlace:59983 or 553) or Oslo S (NSR:StopPlace:59872 or 337). This combines everything from Week 1: fetching nested GraphQL JSON, safely extracting keys, flattening it into a pandas DataFrame, calculating delay minutes from timestamps, and exporting to CSV.


import requests


def flatten_schedule_list(jsonData):
    stop_place = jsonData["data"]["stopPlace"]
    name = stop_place["name"]
    estimated_calls = stop_place["estimatedCalls"]
    clean_schedule_list = []
    for call in estimated_calls:
        realtime = call["realtime"]
        aimed_arrival_time = call["aimedArrivalTime"]
        expected_arrival_time = call["expectedArrivalTime"]
        aimed_departure_time = call["aimedDepartureTime"]
        expected_departure_time = call["expectedDepartureTime"]
        destination = call["destinationDisplay"]["frontText"]
        line_code = call["serviceJourney"]["journeyPattern"]["line"]["publicCode"]
        line_name = call["serviceJourney"]["journeyPattern"]["line"]["name"]
        transport_mode = call["serviceJourney"]["journeyPattern"]["line"][
            "transportMode"
        ]

        clean_schedule_list.append(
            {
                "name": name,
                "realtime": realtime,
                "aimed_arrival_time": aimed_arrival_time,
                "expected_arrival_time": expected_arrival_time,
                "aimed_departure_time": aimed_departure_time,
                "expected_departure_time": expected_departure_time,
                "destination": destination,
                "line_code": line_code,
                "line_name": line_name,
                "transport_mode": transport_mode,
            }
        )
        print(f"flatten list for destination: {destination}")
    return clean_schedule_list


def make_schedule_df(clean_schedule_list):
    import pandas as pd

    df = pd.DataFrame(clean_schedule_list)
    df["name"] = df["name"].fillna("Unknown")  # Add a column for the station name
    df["aimed_arrival_time"] = pd.to_datetime(df["aimed_arrival_time"])
    df["expected_arrival_time"] = pd.to_datetime(df["expected_arrival_time"])
    df["aimed_departure_time"] = pd.to_datetime(df["aimed_departure_time"])
    df["expected_departure_time"] = pd.to_datetime(df["expected_departure_time"])
    df["arrival_delay_minutes"] = (
        df["expected_arrival_time"] - df["aimed_arrival_time"]
    ).dt.total_seconds() / 60
    df["departure_delay_minutes"] = (
        df["expected_departure_time"] - df["aimed_departure_time"]
    ).dt.total_seconds() / 60
    print(f"Created schedule DataFrame with {len(df)} rows")
    return df


def create_schedule_pipeline_output_csv(schedule_df):
    filename = "schedule_pipeline_output_oslos_3.csv"
    schedule_df.to_csv(filename, index=False)
    print(f"Exported schedule DataFrame to {filename}.csv")


url = "https://api.entur.io/journey-planner/v3/graphql"
headers = {"ET-Client-Name": "de-prep-student-enturapp"}
query = {
    "query": """
        query {
            stopPlace(id: "NSR:StopPlace:337") {
                name
                estimatedCalls(timeRange: 72000, numberOfDepartures: 20) {
                    realtime
                    aimedArrivalTime
                    expectedArrivalTime
                    aimedDepartureTime
                    expectedDepartureTime
                    destinationDisplay {
                        frontText
                    }
                    serviceJourney {
                        journeyPattern {
                            line {
                                publicCode
                                name
                                transportMode
                            }
                        }
                    }
                }
            }
        }
    """
}
data = requests.post(url, headers=headers, json=query)
print(f"Returned status code: {data.status_code}")
if data.status_code == 200:
    print("Data retrieved from Entur JourneyPlanner API!")
    jsonData = data.json()
    stop_place = jsonData["data"]["stopPlace"]

    # Good DE habit: add a sanity check so silent ID mismatches fail fast
    assert stop_place["name"] == "Oslo S", f"Unexpected station: {stop_place['name']}"

    # print(
    #     f"Data: {json.dumps(jsonData['data']['stopPlace']['estimatedCalls'], sort_keys=False, indent=4)}"
    # )
    clean_schedule_list = flatten_schedule_list(jsonData)
    schedule_df = make_schedule_df(clean_schedule_list)
    create_schedule_pipeline_output_csv(schedule_df)

else:
    print(f"Error! Returned status code {data.status_code}")
