# Create day5.py by combining Day 4 and pandas:
# 	1. Loop through all timeseries entries in the MET Norway API response and append a clean dictionary (time, temp_c, wind_ms) to a Python list.
# 	2. Load that list into a pandas DataFrame.
# 	3. Add a calculated column temp_f (temp_c * 1.8 + 32), filter out rows where wind_ms < 2.0, and export the final table to ./de-week1/weather_pipeline_output.csv.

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


def make_clean_forecast_list(jsonData):
    timeseries = jsonData["properties"]["timeseries"]
    clean_forecast_list = []
    for forecast in timeseries:
        timestamp = forecast["time"]
        air_temperature = forecast["data"]["instant"]["details"]["air_temperature"]
        wind_speed = forecast["data"]["instant"]["details"]["wind_speed"]
        clean_forecast_list.append(
            {"time": timestamp, "temp_c": air_temperature, "wind_ms": wind_speed}
        )
    return clean_forecast_list


def make_high_wind_forecast_df(clean_forecast_list):
    import pandas as pd

    df = pd.DataFrame(clean_forecast_list)
    df["temp_f"] = df["temp_c"] * 1.8 + 32
    high_wind_df = df[df["wind_ms"] >= 2.0]
    return high_wind_df


def create_weather_pipeline_output_csv(high_wind_df):
    high_wind_df.to_csv("weather_pipeline_output.csv", index=False)


clean_forecast_list = make_clean_forecast_list(jsonData)
high_wind_df = make_high_wind_forecast_df(clean_forecast_list)
create_weather_pipeline_output_csv(high_wind_df)
