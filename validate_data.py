from pathlib import Path
import pandas as pd

DATA_DIR = Path("data")

EXPECTED_ROWS = {
    "in_n_out_model.csv": 1396,
    "whataburger_model.csv": 2015,
    "culvers_model.csv": 1569,
    "top_100_cities.csv": 100,
    "random_100_cities.csv": 100,
    "least_100_cities.csv": 100
}

EXPECTED_COLUMNS = [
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


def main():
    # Validate each final dataset.
    for file, expected_rows in EXPECTED_ROWS.items():
        df = pd.read_csv(
            DATA_DIR / file,
            dtype={"place_geoid": str, "state_fips": str}
        )

        assert len(df) == expected_rows
        assert list(df.columns) == EXPECTED_COLUMNS
        assert df["place_geoid"].is_unique
        assert df["population"].gt(5000).all()
        assert df["competitor_count"].ge(0).all()
        assert df["has_brand"].isin([0, 1]).all()

        print(f"\n{file}: PASSED")
        print("Rows:", len(df))
        print("Columns:", len(df.columns))
        print("Missing values:", df.isna().sum().sum())

    print("\nAll six datasets passed validation!")


if __name__ == "__main__":
    main()