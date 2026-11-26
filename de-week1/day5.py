import pandas as pd

raw_rows = [
    {"time": "2026-11-20T08:00:00Z", "temp_c": 2.1, "wind_ms": 3.4},
    {"time": "2026-11-20T09:00:00Z", "temp_c": -1.5, "wind_ms": 5.0},
]

df = pd.DataFrame(raw_rows)
df["is_freezing"] = df["temp_c"] <= 0  # Adds a new boolean column
freezing_hours = df[df["is_freezing"] == True]  # Filters rows
freezing_hours.to_csv("./de-week1/freezing_forecast.csv", index=False)
