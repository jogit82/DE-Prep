# Fetch the next 12 hours of weather forecasts for your location using the MET Norway snippet above and print each hour's timestamp, air temperature, and wind speed.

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


def print_forecast_for_next_12_hours(jsonData):
    timeseries = jsonData["properties"]["timeseries"]
    print("\nNext 12 hours forecast:")
    for i in range(12):
        forecast = timeseries[i]
        timestamp = forecast["time"]
        air_temperature = forecast["data"]["instant"]["details"]["air_temperature"]
        wind_speed = forecast["data"]["instant"]["details"]["wind_speed"]
        print(
            f"Timestamp: {timestamp}, Air Temperature: {air_temperature}°C, Wind Speed: {wind_speed} m/s"
        )


if response.status_code == 200:
    print("Data retrieved from api.met.no!")
    print_forecast_for_next_12_hours(jsonData)
else:
    print(f"Error! Returned status code {response.status_code}")
    print(f"Message: {response['error']['message']}")
    print(f"Reason: {response['error']['reason']}")
