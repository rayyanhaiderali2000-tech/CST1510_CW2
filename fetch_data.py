from pathlib import Path

import pandas as pd
import requests


URL = "https://api.github.com/orgs/python/repos"
PARAMS = {"per_page": 100}

RECORDS_KEY = None

RENAME = {}

KEEP = [
    "name",
    "language",
    "stargazers_count",
    "forks_count",
    "open_issues_count",
    "size",
    "created_at",
]

MUST_HAVE = ["language"]

RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"


def get_data():
    """Fetch repository data from the GitHub API."""
    try:
        response = requests.get(URL, params=PARAMS, timeout=15)
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:
        print(f"API request failed: {error}")
        return None


def make_table(data):
    """Convert API JSON data into a Pandas DataFrame."""
    if data is None:
        return pd.DataFrame()

    records = data.get(RECORDS_KEY, []) if RECORDS_KEY else data

    if not isinstance(records, list):
        print("Unexpected API data format.")
        return pd.DataFrame()

    return pd.json_normalize(records, sep="_")


def tidy_data(df):
    """Keep required columns and remove incomplete records."""
    if df.empty:
        return df

    missing_columns = [column for column in KEEP if column not in df.columns]

    if missing_columns:
        raise ValueError(f"Missing expected columns: {missing_columns}")

    df = df[KEEP].copy()
    df = df.rename(columns=RENAME)
    df = df.dropna(subset=MUST_HAVE)

    return df


def save_data(df):
    """Save cleaned data as a CSV file."""
    RAW_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_FILE, index=False)
    print(f"Saved {len(df)} records to {RAW_FILE}")


def main():
    data = get_data()

    if data is None:
        return

    df = make_table(data)
    clean_df = tidy_data(df)

    if clean_df.empty:
        print("No usable records found.")
        return

    save_data(clean_df)


if __name__ == "__main__":
    main()
