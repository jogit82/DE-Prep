# Start from an official, lightweight Python 3.11 Linux image
FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Install required Python libraries inside the container
RUN pip install --no-cache-dir pandas pyarrow sqlalchemy "psycopg[binary]"

# Copy your data file and script from your laptop into the container's /app folder
COPY *.parquet .
COPY ingest_to_postgres.py .

# Command that runs automatically when the container starts
ENTRYPOINT ["python", "ingest_to_postgres.py"]

# docker run --rm --network=de-week3_default oslo-ingest:v1