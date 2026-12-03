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

    # Create binary target: 1 = has restaurant, 0 = does not
    df["has_brand"] = (df[brand_column] > 0).astype(int)

    # Count competitors without including the target brand
    df["competitor_count"] = (
        df["total_restaurants"] - df[brand_column]
    )

    # Select columns for logistic regression
    df = df[
        [
            "city_state",
            "state_fips",
            "place_geoid",
            "population",
            "median_household_income",
            "competitor_count",
            "has_brand"
        ]
    ]

    df.to_csv(DATA_DIR / filename, index=False)

    print(f"\n{filename}")
    print(f"Total cities: {len(df)}")
    print(f"Has brand: {(df['has_brand'] == 1).sum()}")
    print(f"No brand: {(df['has_brand'] == 0).sum()}")


prepare_dataset(
    IN_N_OUT_STATES,
    "restaurants_in_n_out",
    "in_n_out_model.csv"
)

prepare_dataset(
    WHATABURGER_STATES,
    "restaurants_whataburger",
    "whataburger_model.csv"
)

prepare_dataset(
    CULVERS_STATES,
    "restaurants_culvers",
    "culvers_model.csv"
)


# Select the 10 largest cities by population
top10 = cities.nlargest(10, "population").copy()

# Save all demographic and restaurant data
top10.to_csv(
    DATA_DIR / "top_10_cities.csv",
    index=False
)

print("\n=== TOP 10 CITIES ===")
print(top10[
    [
        "city_state",
        "population",
        "median_household_income",
        "total_restaurants"
    ]
].to_string(index=False))

print("\nSaved to: data/top_10_cities.csv")