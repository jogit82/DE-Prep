import json

import requests

url = "https://api.met.no/weatherapi/locationforecast/2.0/compact"
parameters = {
    "lat": "60.0741",
    "lon": "11.1381",
}
user_agent = "MyPythonApp/1.0 hueyjiuan.chong16@gmail.com"

headers = {"User-Agent": user_agent}

response = requests.get(url, headers=headers, params=parameters)
jsonData = response.json()
if response.status_code == 200:
    print("Data retrieved from api.met.no!")
    print(f"Data: {json.dumps(jsonData['geometry'], sort_keys=False, indent=4)}")
else:
    print(f"Error! Returned status code {response.status_code}")
    print(f"Message: {response['error']['message']}")
    print(f"Reason: {response['error']['reason']}")

