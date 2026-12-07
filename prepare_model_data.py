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

# Same columns for all four datasets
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

print("\nAll four datasets have the same columns.")
print("Data preparation completed!")