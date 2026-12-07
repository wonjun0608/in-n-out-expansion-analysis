from pathlib import Path
import pandas as pd
import geopandas as gpd
from match_all_states import download_boundary

DATA_DIR = Path("data")

# Load existing Census data
census = pd.read_csv(
    DATA_DIR / "census_places_2024.csv",
    dtype={
        "state_fips": str,
        "place_geoid": str
    }
)

# Get all state FIPS codes
states = sorted(census["state_fips"].unique())

all_results = []

for fips in states:

    print(f"\nProcessing state {fips}...")

    # Reuse existing files or download missing files
    boundary_file = download_boundary(fips)

    # Read land area from Census boundaries
    cities = gpd.read_file(boundary_file)

    cities = cities[["GEOID", "ALAND"]].copy()

    cities = cities.rename(columns={
        "GEOID": "place_geoid",
        "ALAND": "land_area_m2"
    })

    # Convert square meters to square miles
    cities["land_area_sq_miles"] = (
        cities["land_area_m2"] / 2589988.110336
    )

    all_results.append(cities)

    print(f"Collected {len(cities):,} places")

# Combine all states
combined = pd.concat(
    all_results,
    ignore_index=True
)

combined = combined.drop_duplicates(
    subset=["place_geoid"]
)

# Save land area data
combined.to_csv(
    DATA_DIR / "census_land_area_2024.csv",
    index=False
)

print("\n=== LAND AREA RESULTS ===")
print("Total places:", len(combined))
print(combined.head(10))

print("\nSaved to: data/census_land_area_2024.csv")