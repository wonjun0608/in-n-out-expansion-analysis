from pathlib import Path
import sqlite3
import pandas as pd

DATA_DIR = Path("data")
DB_FILE = DATA_DIR / "in_n_out.db"

# All 41 states and regions with collected restaurant data
STATE_FIPS = {
    "01", "02", "04", "05", "06", "08",
    "11", "12", "13", "15", "16", "17",
    "18", "19", "20", "21", "22", "24",
    "25", "26", "27", "28", "29", "31",
    "32", "34", "35", "36", "37", "39",
    "40", "41", "42", "45", "47", "48",
    "49", "51", "53", "55", "72"
}


def main():
    cities = pd.read_csv(
        DATA_DIR / "city_analysis.csv",
        dtype={"place_geoid": str, "state_fips": str}
    )

    restaurants = pd.read_csv(
        DATA_DIR / "restaurants_with_cities.csv",
        dtype={"place_geoid": str}
    )

    # Restrict cities to the 41 collected states and regions.
    cities["state_fips"] = cities["state_fips"].str.zfill(2)

    cities = cities[
        cities["state_fips"].isin(STATE_FIPS)
    ].copy()

    # Keep only restaurants with matched Census places.
    matched_restaurants = restaurants.dropna(
        subset=["place_geoid"]
    ).copy()

    # Keep only restaurants with available Census demographics.
    valid_cities = matched_restaurants["place_geoid"].isin(
        cities["place_geoid"]
    )

    excluded_count = (~valid_cities).sum()

    print("Restaurants excluded due to missing Census GEOID:",
        excluded_count)

    matched_restaurants = matched_restaurants[
        valid_cities
    ].copy()

    # Verify that every remaining restaurant has a valid city.
    assert matched_restaurants["place_geoid"].isin(
        cities["place_geoid"]
    ).all()

    # Create a separate table for restaurant brands.
    chains = pd.DataFrame({
        "brand": sorted(restaurants["brand"].dropna().unique())
    })

    chains.insert(0, "chain_id", range(1, len(chains) + 1))

    matched_restaurants = matched_restaurants.merge(
        chains,
        on="brand",
        how="left",
        validate="many_to_one"
    )

    # Validate the data before creating the database.
    assert cities["place_geoid"].is_unique
    assert cities["state_fips"].nunique() == len(STATE_FIPS)
    assert chains["chain_id"].is_unique
    assert matched_restaurants["chain_id"].notna().all()

    with sqlite3.connect(DB_FILE) as conn:
        cities.to_sql(
            "cities", conn, if_exists="replace", index=False
        )

        chains.to_sql(
            "chains", conn, if_exists="replace", index=False
        )

        matched_restaurants.to_sql(
            "restaurants", conn, if_exists="replace", index=False
        )

        # Create indexes for faster queries.
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_cities_geoid "
            "ON cities(place_geoid)"
        )

        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_restaurants_geoid "
            "ON restaurants(place_geoid)"
        )

        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_restaurants_chain "
            "ON restaurants(chain_id)"
        )

        # Print the number of rows in each table.
        for table in ["cities", "chains", "restaurants"]:
            count = conn.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count} rows")

        print(
            "States and regions:",
            cities["state_fips"].nunique()
        )

    print("\nAll database validation checks passed!")
    print(f"Database saved to: {DB_FILE}")


if __name__ == "__main__":
    main()