from pathlib import Path
import os
import requests
import pandas as pd

DATA_DIR = Path("data")

CENSUS_API_KEY = os.environ.get("CENSUS_API_KEY")

if not CENSUS_API_KEY:
    raise RuntimeError("CENSUS_API_KEY is missing.")

# Census ACS 2024 API
url = "https://api.census.gov/data/2024/acs/acs5"

params = {
    "get": "NAME,B01002_001E,B25077_001E",
    "for": "place:*",
    "in": "state:*",
    "key": CENSUS_API_KEY
}

print("Downloading additional Census data...")

response = requests.get(
    url,
    params=params,
    timeout=120
)

response.raise_for_status()

print("Status code:", response.status_code)
print("Content type:", response.headers.get("Content-Type"))
print("Response:", response.text[:500])

rows = response.json()

df = pd.DataFrame(
    rows[1:],
    columns=rows[0]
)

# Rename columns
df = df.rename(columns={
    "NAME": "city_state",
    "B01002_001E": "median_age",
    "B25077_001E": "median_house_value",
    "state": "state_fips",
    "place": "place_fips"
})

# Convert values to numbers
for col in ["median_age", "median_house_value"]:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

    df.loc[df[col] < 0, col] = pd.NA

# Create geographic identifier
df["place_geoid"] = (
    df["state_fips"] + df["place_fips"]
)

# Save additional data
df.to_csv(
    DATA_DIR / "census_extra_2024.csv",
    index=False
)

print("\n=== ADDITIONAL CENSUS DATA ===")
print("Total places:", len(df))

print(df[
    [
        "city_state",
        "median_age",
        "median_house_value"
    ]
].head(10))

print("\nSaved to: data/census_extra_2024.csv")