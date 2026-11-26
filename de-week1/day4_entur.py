# Query the open Entur JourneyPlanner GraphQL API (https://entur.io) using requests.post() with header "ET-Client-Name": "de-prep-student" to fetch live departures from Oslo S (NSR:StopPlace:59872).


import requests

url = "https://api.entur.io/journey-planner/v3/graphql"
headers = {"ET-Client-Name": "de-prep-student-enturapp"}


def print_entur_departures(jsonData):
    stop_place = jsonData["data"]["stopPlace"]
    name = stop_place["name"]
    estimated_calls = stop_place["estimatedCalls"]
    print(f"\nLive departures from {name}:")
    for call in estimated_calls:
        expected_departure_time = call["expectedDepartureTime"]
        aimed_departure_time = call["aimedDepartureTime"]
        realtime = call["realtime"]
        cancellation = call["cancellation"]
        quay_code = call["quay"]["publicCode"]
        destination = call["destinationDisplay"]["frontText"]
        line_code = call["serviceJourney"]["journeyPattern"]["line"]["publicCode"]
        line_name = call["serviceJourney"]["journeyPattern"]["line"]["name"]
        transport_mode = call["serviceJourney"]["journeyPattern"]["line"][
            "transportMode"
        ]

        print(
            f"Expected Departure: {expected_departure_time}, Aimed Departure: {aimed_departure_time}, "
            f"Realtime: {realtime}, Cancellation: {cancellation}, Quay: {quay_code}, "
            f"Destination: {destination}, Line: {line_code} - {line_name} ({transport_mode})"
        )


query = {
    "query": """
        query {
            stopPlace(id: "NSR:StopPlace:59872") {
                name
                estimatedCalls(numberOfDepartures: 10, timeRange: 7200) {
                    expectedDepartureTime
                    aimedDepartureTime
                    realtime
                    cancellation
                    quay {
                        publicCode
                    }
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
print(f"Status code: {data.status_code}")
if data.status_code == 200:
    print("Data retrieved from Entur JourneyPlanner API!")
    jsonData = data.json()
    print_entur_departures(jsonData)
else:
    print(f"Error! Returned status code {data.status_code}")
