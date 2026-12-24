
from pathlib import Path

import pandas as pd
import requests


URL = "https://api.github.com/orgs/{org}/repos"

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


class GitHubRepoFetcher:
    """Fetch, clean and save GitHub repository data."""

    def __init__(self, org="python", per_page=100, raw_file=RAW_FILE):
        self.org = org
        self.params = {"per_page": per_page}
        self.raw_file = Path(raw_file)
        self.data = []
        self.df = pd.DataFrame()

    def fetch(self):
        """Fetch repository data from the GitHub API."""
        try:
            url = URL.format(org=self.org)
            response = requests.get(
                url,
                params=self.params,
                timeout=15
            )
            response.raise_for_status()
            self.data = response.json()

            if not isinstance(self.data, list):
                print("Unexpected API data format.")
                self.data = []
                return False

            return True

        except requests.exceptions.RequestException as error:
            print(f"API request failed: {error}")
            self.data = []
            return False

    def make_table(self):
        """Convert the API data into a Pandas DataFrame."""
        if not isinstance(self.data, list) or not self.data:
            self.df = pd.DataFrame()
        else:
            self.df = pd.json_normalize(self.data, sep="_")

        return self.df

    def tidy_data(self):
        """Keep required columns and remove incomplete records."""
        if self.df.empty:
            return self.df

        missing_columns = [
            column for column in KEEP
            if column not in self.df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing expected columns: {missing_columns}"
            )

        self.df = self.df[KEEP].copy()
        self.df = self.df.dropna(subset=MUST_HAVE)

        return self.df

    def save_data(self):
        """Save cleaned repository data to CSV."""
        self.raw_file.parent.mkdir(parents=True, exist_ok=True)
        self.df.to_csv(self.raw_file, index=False)

        print(
            f"Saved {len(self.df)} records to {self.raw_file}"
        )

    def run(self):
        """Run the complete data collection process."""
        self.fetch()

        if not self.data:
            return False

        self.make_table()
        self.tidy_data()

        if self.df.empty:
            print("No usable records found.")
            return False

        self.save_data()
        return True


def get_data():
    """Fetch repository data using the default organisation."""
    fetcher = GitHubRepoFetcher()
    if fetcher.fetch():
        return fetcher.data
    return None


def make_table(data):
    """Convert API JSON data into a DataFrame."""
    if data is None or not isinstance(data, list):
        return pd.DataFrame()

    return pd.json_normalize(data, sep="_")


def tidy_data(df):
    """Keep required columns and remove incomplete records."""
    if df.empty:
        return df

    missing_columns = [
        column for column in KEEP
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing expected columns: {missing_columns}"
        )

    df = df[KEEP].copy()
    return df.dropna(subset=MUST_HAVE)


def save_data(df):
    """Save cleaned data as a CSV file."""
    RAW_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_FILE, index=False)
    print(f"Saved {len(df)} records to {RAW_FILE}")


def main():
    fetcher = GitHubRepoFetcher()
    fetcher.run()


if __name__ == "__main__":
    main()
