from pathlib import Path
import pandas as pd

DATA_DIR = Path("data")

cities = pd.read_csv(
    DATA_DIR / "city_analysis.csv",
    dtype={"state_fips": str, "place_geoid": str}
)

cities["state_fips"] = cities["state_fips"].str.zfill(2)

# States for each brand
IN_N_OUT_STATES = {
    "06", "04", "49", "48", "08"
}

WHATABURGER_STATES = {
    "48", "35", "40", "04", "29", "12",
    "22", "45", "13", "01", "47", "05", "28"
}

CULVERS_STATES = {
    "27", "55", "19", "29", "26",
    "17", "39", "18", "21"
}

# All 41 states and regions with collected restaurant data
COLLECTED_STATES = {
    "01", "02", "04", "05", "06", "08",
    "11", "12", "13", "15", "16", "17",
    "18", "19", "20", "21", "22", "24",
    "25", "26", "27", "28", "29", "31",
    "32", "34", "35", "36", "37", "39",
    "40", "41", "42", "45", "47", "48",
    "49", "51", "53", "55", "72"
}

# Same columns for all five datasets
COLUMNS = [
    "city_state",
    "state_fips",
    "place_geoid",
    "population",
    "median_household_income",
    "population_density",
    "median_age",
    "median_house_value",
    "competitor_count",
    "has_brand"
]


def save_dataset(df, brand_column, filename):

    df = df.copy()

    # Create binary target
    df["has_brand"] = (
        df[brand_column] > 0
    ).astype(int)

    # Count competitors excluding the target brand
    df["competitor_count"] = (
        df["total_restaurants"] - df[brand_column]
    )

    # Use the same columns for every dataset
    df = df[COLUMNS]

    # Save CSV
    df.to_csv(DATA_DIR / filename, index=False)

    print(f"\n=== {filename} ===")
    print(f"Total cities: {len(df)}")
    print(f"Total columns: {len(df.columns)}")
    print(f"Has brand: {(df['has_brand'] == 1).sum()}")
    print(f"No brand: {(df['has_brand'] == 0).sum()}")

    print("\nMissing values:")
    print(df.isna().sum())

    return df


def prepare_dataset(states, brand_column, filename):

    # Select cities with more than 5,000 people
    df = cities[
        cities["state_fips"].isin(states)
        & (cities["population"] > 5000)
    ].copy()

    # Remove missing or invalid income values
    df = df[
        df["median_household_income"].notna()
        & (df["median_household_income"] > 0)
    ].copy()

    save_dataset(df, brand_column, filename)


# In-N-Out dataset
prepare_dataset(
    IN_N_OUT_STATES,
    "restaurants_in_n_out",
    "in_n_out_model.csv"
)

# Whataburger dataset
prepare_dataset(
    WHATABURGER_STATES,
    "restaurants_whataburger",
    "whataburger_model.csv"
)

# Culver's dataset
prepare_dataset(
    CULVERS_STATES,
    "restaurants_culvers",
    "culvers_model.csv"
)


# ==========================================
# Top 100 Cities
# ==========================================

# Select the 100 largest Census places by population
top100 = cities.nlargest(100, "population").copy()

# Use In-N-Out as the target brand
top100 = save_dataset(
    top100,
    "restaurants_in_n_out",
    "top_100_cities.csv"
)

print("\n=== TOP 100 CITIES ===")
print(top100.to_string(index=False))


# Select cities from regions with collected restaurant data
eligible_cities = cities[
    cities["state_fips"].isin(COLLECTED_STATES)
    & (cities["population"] > 5000)
    & (cities["median_household_income"] > 0)
].copy()

# Remove cities with missing demographic values
eligible_cities = eligible_cities.dropna(
    subset=[
        "population",
        "median_household_income",
        "population_density",
        "median_age",
        "median_house_value"
    ]
)

# Randomly select 100 different cities

random100 = eligible_cities.sample(
    n=100,
    replace=False,
    random_state=42
)

# Use In-N-Out as the target brand
random100 = save_dataset(
    random100,
    "restaurants_in_n_out",
    "random_100_cities.csv"
)

print("\n=== RANDOM 100 CITIES ===")
print(random100.to_string(index=False))

# Verify the random dataset
assert len(random100) == 100
assert random100["place_geoid"].is_unique
assert random100.isna().sum().sum() == 0
assert list(random100.columns) == COLUMNS



# 100 Least Populated Cities

# Select the 100 smallest eligible cities by population
least100 = eligible_cities.nsmallest(
    100,
    "population"
).copy()

# Use In-N-Out as the target brand
least100 = save_dataset(
    least100,
    "restaurants_in_n_out",
    "least_100_cities.csv"
)

print("\n=== 100 LEAST POPULATED CITIES ===")
print(least100.to_string(index=False))

# Verify the dataset
assert len(least100) == 100
assert least100["place_geoid"].is_unique
assert least100.isna().sum().sum() == 0
assert list(least100.columns) == COLUMNS

print("\nAll six datasets have the same columns.")
print("Data preparation completed!")