from pathlib import Path
import pandas as pd

DATA_DIR = Path("data")

# Load original Census data
census = pd.read_csv(
    DATA_DIR / "census_places_2024.csv",
    dtype=str
)

# Load additional Census statistics
extra = pd.read_csv(
    DATA_DIR / "census_extra_2024.csv",
    dtype={"place_geoid": str}
)

# Load land area data
land = pd.read_csv(
    DATA_DIR / "census_land_area_2024.csv",
    dtype={"place_geoid": str}
)

# Merge median age and median house value
merged = census.merge(
    extra[[
        "place_geoid",
        "median_age",
        "median_house_value"
    ]],
    on="place_geoid",
    how="left",
    validate="one_to_one"
)

# Merge land area
merged = merged.merge(
    land[[
        "place_geoid",
        "land_area_sq_miles"
    ]],
    on="place_geoid",
    how="left",
    validate="one_to_one"
)

# Convert numeric columns
for col in ["population", "median_household_income"]:
    merged[col] = pd.to_numeric(
        merged[col],
        errors="coerce"
    )

# Avoid division by zero
merged.loc[
    merged["land_area_sq_miles"] <= 0,
    "land_area_sq_miles"
] = float("nan")

# Calculate population density
merged["population_density"] = (
    merged["population"] /
    merged["land_area_sq_miles"]
).round(2)

# Save updated Census data
merged.to_csv(
    DATA_DIR / "census_places_updated_2024.csv",
    index=False
)

print("\n=== MERGED CENSUS DATA ===")
print("Total places:", len(merged))

print(merged[[
    "city_state",
    "population",
    "median_age",
    "median_house_value",
    "population_density"
]].head(10).to_string(index=False))

# Check missing values
print("\n=== MISSING VALUES ===")
print(merged.isna().sum())

print("\n=== TOP 100 REQUIRED STATES ===")

top100 = merged.nlargest(100, "population")

print(sorted(top100["state_fips"].unique()))

# Check restaurant data coverage
covered_states = {
    "01", "04", "05", "06", "08", "12", "13",
    "17", "18", "19", "20", "21", "22", "26",
    "27", "28", "29", "32", "35", "36", "37",
    "39", "40", "41", "42", "45", "47", "48",
    "49", "53", "55"
}

missing_states = (
    set(top100["state_fips"]) - covered_states
)

print("\nMissing restaurant states:")
print(sorted(missing_states))

print("\nSaved to: data/census_places_updated_2024.csv")