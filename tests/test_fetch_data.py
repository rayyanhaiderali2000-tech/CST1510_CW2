import tempfile
import unittest
from pathlib import Path

import pandas as pd

from fetch_data import GitHubRepoFetcher


class TestGitHubRepoFetcher(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.csv_path = Path(self.temp_dir.name) / ("raw" + chr(46) + "csv")
        self.fetcher = GitHubRepoFetcher(
            org="python",
            per_page=10,
            raw_file=self.csv_path
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_initial_settings(self):
        self.assertEqual(self.fetcher.org, "python")
        self.assertEqual(self.fetcher.params["per_page"], 10)
        self.assertEqual(self.fetcher.data, [])

    def test_make_table(self):
        self.fetcher.data = [
            {
                "name": "Python",
                "language": "Python",
                "stargazers_count": 100,
                "forks_count": 20,
                "open_issues_count": 5,
                "size": 1000,
                "created_at": "2020-01-01"
            }
        ]

        df = self.fetcher.make_table()

        self.assertEqual(len(df), 1)
        self.assertEqual(df.iloc[0]["name"], "Python")

    def test_tidy_data(self):
        self.fetcher.data = [
            {
                "name": "Python",
                "language": "Python",
                "stargazers_count": 100,
                "forks_count": 20,
                "open_issues_count": 5,
                "size": 1000,
                "created_at": "2020-01-01"
            }
        ]

        self.fetcher.make_table()
        df = self.fetcher.tidy_data()

        self.assertEqual(len(df), 1)
        self.assertEqual(df.columns.tolist(), [
            "name", "language", "stargazers_count",
            "forks_count", "open_issues_count",
            "size", "created_at"
        ])

    def test_save_data(self):
        self.fetcher.df = pd.DataFrame([
            {
                "name": "Python",
                "language": "Python",
                "stargazers_count": 100,
                "forks_count": 20,
                "open_issues_count": 5,
                "size": 1000,
                "created_at": "2020-01-01"
            }
        ])

        self.fetcher.save_data()

        self.assertTrue(self.csv_path.exists())
        self.assertEqual(len(pd.read_csv(self.csv_path)), 1)

    def test_run_without_api(self):
        self.fetcher.fetch = lambda: setattr(
            self.fetcher,
            "data",
            [{
                "name": "Python",
                "language": "Python",
                "stargazers_count": 100,
                "forks_count": 20,
                "open_issues_count": 5,
                "size": 1000,
                "created_at": "2020-01-01"
            }]
        )

        result = self.fetcher.run()

        self.assertTrue(result)
        self.assertTrue(self.csv_path.exists())


if __name__ == "__main__":
    unittest.main()
