import pandas as pd

# Read your existing Oslo S CSV from Week 1/2
df = pd.read_csv("./de-week1/schedule_pipeline_output_oslos_4.csv")

# Convert the timestamp string to a real datetime object so Postgres stores it as TIMESTAMP
df["aimed_departure_time"] = pd.to_datetime(df["aimed_departure_time"])

# Save as Parquet (requires pyarrow: pip install pyarrow)
df.to_parquet("./de-week3/oslo_departures_4.parquet", index=False)

print(
    f"Created oslo_departures_4.parquet with {len(df)} rows and columns:\n{df.dtypes}"
)
