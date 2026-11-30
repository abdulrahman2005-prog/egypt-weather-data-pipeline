
import openmeteo_requests
import pandas as pd
import requests_cache
from retry_requests import retry
from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

# Get dates using Cairo local time
today_cairo = datetime.now(ZoneInfo("Africa/Cairo")).date()

start_date = "2025-01-01"
end_date = (today_cairo - timedelta(days=1)).isoformat()

# 1. API Configuration

API_URL = "https://archive-api.open-meteo.com/v1/archive"

params = {
    "latitude": 30.0626,
    "longitude": 31.2497,
    "start_date": start_date,
"end_date": end_date,
    "hourly": [
        "temperature_2m",
        "relative_humidity_2m",
        "rain",
        "wind_speed_10m"
    ],
    "timezone": "Africa/Cairo"
}

# 2. Setup API Client

cache_session = requests_cache.CachedSession(
    ".cache",
    expire_after=-1
)

retry_session = retry(
    cache_session,
    retries=5,
    backoff_factor=0.2
)

openmeteo = openmeteo_requests.Client(
    session=retry_session
)

# 3. Extract Data from API

print("Requesting weather data from Open-Meteo...")

responses = openmeteo.weather_api(
    API_URL,
    params=params
)

response = responses[0]

print("\nLocation Information")
print(f"Latitude: {response.Latitude()}")
print(f"Longitude: {response.Longitude()}")
print(f"Elevation: {response.Elevation()} m")
print(f"Timezone: {response.Timezone().decode()}")

# 4. Process Hourly Data

hourly = response.Hourly()

hourly_temperature_2m = (
    hourly.Variables(0).ValuesAsNumpy()
)

hourly_relative_humidity_2m = (
    hourly.Variables(1).ValuesAsNumpy()
)

hourly_rain = (
    hourly.Variables(2).ValuesAsNumpy()
)

hourly_wind_speed_10m = (
    hourly.Variables(3).ValuesAsNumpy()
)
# 5. Create Date Column

hourly_data = {
    "date": pd.date_range(
        start=pd.to_datetime(
            hourly.Time(),
            unit="s",
            utc=True
        ),
        end=pd.to_datetime(
            hourly.TimeEnd(),
            unit="s",
            utc=True
        ),
        freq=pd.Timedelta(
            seconds=hourly.Interval()
        ),
        inclusive="left"
    ).tz_convert(
        response.Timezone().decode()
    )
}

# 6. Create DataFrame

hourly_data["temperature_2m"] = (
    hourly_temperature_2m
)

hourly_data["relative_humidity_2m"] = (
    hourly_relative_humidity_2m
)

hourly_data["rain"] = hourly_rain

hourly_data["wind_speed_10m"] = (
    hourly_wind_speed_10m
)

hourly_dataframe = pd.DataFrame(
    data=hourly_data
)

# 7. Save Data to CSV

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA_FOLDER = (
    PROJECT_ROOT / "data" / "raw"
)

RAW_DATA_FOLDER.mkdir(
    parents=True,
    exist_ok=True
)

output_file = (
    RAW_DATA_FOLDER / "cairo_weather.csv"
)

hourly_dataframe.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

# 8. Display Result

print("\nExtraction completed successfully!")

print(f"Total records: {len(hourly_dataframe)}")

print(f"Saved file: {output_file}")

print("\nFirst 5 records:")
print(hourly_dataframe.head())

print("\nDataFrame information:")
print(hourly_dataframe.info())

# Data Exploration

print("\n--- Statistical Summary ---")
print(hourly_dataframe.describe())

print("\n--- Missing Values ---")
print(hourly_dataframe.isnull().sum())

print("\n--- Duplicate Rows ---")
print(hourly_dataframe.duplicated().sum())

print("\n--- Date Range ---")
print(hourly_dataframe["date"].min())
print(hourly_dataframe["date"].max())

# Data Quality Checks

print("\n--- Value Range Checks ---")

print("Temperature below -50 or above 60:")
print(
    hourly_dataframe[
        (hourly_dataframe["temperature_2m"] < -50) |
        (hourly_dataframe["temperature_2m"] > 60)
    ]
)

print("\nHumidity outside 0-100:")
print(
    hourly_dataframe[
        (hourly_dataframe["relative_humidity_2m"] < 0) |
        (hourly_dataframe["relative_humidity_2m"] > 100)
    ]
)

print("\nNegative rain values:")
print(hourly_dataframe[hourly_dataframe["rain"] < 0])

print("\nNegative wind speed:")
print(hourly_dataframe[hourly_dataframe["wind_speed_10m"] < 0])

print("\n--- Time Continuity ---")
print("Number of timestamps:", hourly_dataframe["date"].nunique())
print("Expected timestamps:", 168)