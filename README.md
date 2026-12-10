# The Hypothetical Expansion of Regional Fast Food Chains

## Project Overview

This project explores potential locations for the expansion of three regional fast food chains: In-N-Out, Whataburger, and Culver's. We collected demographic and restaurant data, combined them into city-level datasets, and prepared the data for logistic regression analysis.

## Data Sources

- U.S. Census ACS 2024 (5-year estimates): Population, median household income, median age, and median house value.
- TIGER/Line 2024: Census place boundaries and land area.
- OpenStreetMap and Geofabrik: Restaurant locations and geographic information.

## Data Collection Summary

| Category | Count |
|---|---:|
| Census places | 32,330 |
| States and regions covered by restaurant data | 41 |
| Restaurant brands | 8 |
| Restaurant records | 18,123 |
| Successfully matched records | 16,284 |
| Unmatched records | 1,839 |
| Spatial matching rate | 89.85% |

## Project Files

| File | Description |
|---|---|
| collect_data.py | Original data collection script |
| collect_extra_census.py | Collects median age and house value |
| collect_land_area.py | Collects land area data |
| collect_all_states.py | Downloads and extracts restaurant data |
| match_all_states.py | Matches restaurants to Census places |
| merge_census_data.py | Combines demographic data |
| merge_city_data.py | Combines Census data and restaurant counts |
| create_database.py | Creates the SQLite database |
| prepare_model_data.py | Creates the final six datasets |
| requirements.txt | Lists required Python libraries |

## Installation

Python 3 and internet access are required for collecting new data.

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required libraries:

```bash
pip install -r requirements.txt
```

For Census API requests, obtain an API key from https://api.census.gov/data/key_signup.html and set it as an environment variable:

```bash
export CENSUS_API_KEY="YOUR_API_KEY"
```

## Reproducing the Datasets

The collected CSV files are included in the repository. Users can regenerate the final six datasets without downloading the original geographic files again.

```bash
python prepare_model_data.py
```

To update the restaurant data and rebuild the integrated datasets, run the following scripts in order:

```bash
python collect_extra_census.py
python collect_land_area.py
python merge_census_data.py
python collect_all_states.py
python match_all_states.py
python merge_city_data.py
python prepare_model_data.py
```

These commands use the existing census_places_2024.csv file. Restaurant collection may take a significant amount of time because of the size of the OpenStreetMap files. Previously processed states are skipped.

## Final Datasets

All six datasets are stored in the data folder.

| Dataset | Rows | Columns |
|---|---:|---:|
| in_n_out_model.csv | 1,396 | 10 |
| whataburger_model.csv | 2,015 | 10 |
| culvers_model.csv | 1,569 | 10 |
| top_100_cities.csv | 100 | 10 |
| random_100_cities.csv | 100 | 10 |
| least_100_cities.csv | 100 | 10 |

The brand-specific datasets include places with populations greater than 5,000 and valid positive household income values.

The random and least populated datasets use places with populations greater than 5,000, complete demographic values, and collected restaurant data. The random dataset uses a fixed random seed of 42.

## Data Dictionary

| Column | Description |
|---|---|
| city_state | Census place and state name |
| state_fips | State geographic identifier |
| place_geoid | Unique Census place identifier |
| population | Total population |
| median_household_income | Median annual household income in dollars |
| population_density | Population per square mile of land |
| median_age | Median age in years |
| median_house_value | Median value of owner-occupied housing in dollars |
| competitor_count | Number of tracked restaurant locations excluding the target brand |
| has_brand | 1 if the target brand was observed, otherwise 0 |

The top, random, and least populated datasets use In-N-Out as their target brand.

## Data Cleaning and Validation

We removed repeated OpenStreetMap records using their OSM types and IDs. Restaurant coordinates were matched to official Census place boundaries using GeoPandas.

We also checked dataset sizes, column names, missing values, and duplicate geographic identifiers. Assertions were added to verify the random and least populated datasets.

To validate all six final datasets, run:

```bash
python validate_data.py
```

This script checks row counts, column names, duplicate
GEOIDs, population requirements, competitor counts,
and brand labels. All six datasets passed validation.

## Data Limitations

- OpenStreetMap may not contain every restaurant location.
- A has_brand value of 0 means that the brand was not found in our collected data.
- Restaurant coverage is limited to 41 states and regions.
- Restaurant counts should not be interpreted as zero in regions where data was not collected.
- Competitor counts include only the selected restaurant brands.
- Some demographic values are missing in the brand-specific datasets.


## References

- U.S. Census ACS: https://api.census.gov/data/2024/acs/acs5.html
- TIGER/Line: https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html
- OpenStreetMap: https://www.openstreetmap.org/
- Geofabrik: https://download.geofabrik.de/
- Overpass Turbo: https://overpass-turbo.eu/

Restaurant location data © OpenStreetMap contributors.

## Team Members

- Wonjun Kim
- Kyungmin Lee
- Gregory Michaels

