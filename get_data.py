import requests
import pandas as pd

URL = "https://archive-api.open-meteo.com/v1/archive"

params = {
    "latitude": 6.1319,
    "longitude": 1.2228,
    "start_date": "2016-01-01",
    "end_date": "2025-12-31",
    "daily": [
        "temperature_2m_max",
        "temperature_2m_min",
        "temperature_2m_mean",
        "precipitation_sum",
        "wind_speed_10m_max",
    ],
    "timezone": "Africa/Abidjan",
}

response = requests.get(URL, params=params, timeout=60)
response.raise_for_status()

data = response.json()
df = pd.DataFrame(data["daily"])
df.to_csv("data/raw/lome_weather_raw.csv", index=False)

print(df.shape)
print(df.head())