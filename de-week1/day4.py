import json
import os

import requests
from dotenv import load_dotenv

load_dotenv("../.env")
client_id = os.getenv("CLIENT_ID")
client_secret = os.getenv("CLIENT_SECRET")
url = "https://frost.met.no/observations/v0.jsonld"
parameters = {
    "sources": "SN18700,SN90450",
    "elements": "mean(air_temperature P1D),sum(precipitation_amount P1D),mean(wind_speed P1D)",
    "referencetime": "2026-11-24/2026-11-25",
    "qualities": "0,1,2",  # for /v0.jsonld
}

# 'qualitycodes': '0,1,2,4,undefined', for frost-rc.met.no

r = requests.get(url, parameters, auth=(client_id, ""))
jsonData = r.json()
if r.status_code == 200:
    data = jsonData["data"]
    print("Data retrieved from frost.met.no!")
else:
    print(f"Error! Returned status code {r.status_code}")
    print(f"Message: {jsonData['error']['message']}")
    print(f"Reason: {jsonData['error']['reason']}")

first_observation = data[0]["observations"]
referenceTime = data[0]["referenceTime"]
sourceId = data[0]["sourceId"]
print(f"First observation: {referenceTime} from source {sourceId}")
print(f"Data: {json.dumps(first_observation, sort_keys=False, indent=4)}")

# Klofta
# • Latitude: 60.0741° N (60° 4' 26.65" N)
# • Longitude: 11.1381° E (11° 8' 16.98" E
