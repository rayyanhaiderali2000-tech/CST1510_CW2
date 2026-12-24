import unittest
import sqlite3
import tempfile
from pathlib import Path

import pandas as pd

from app_model.schema import create_user_table
from app_model.users import register_user, login_user, get_user
from app_model.records import (
    load_csv,
    get_all_records,
    count_records,
    search_records,
    add_record,
    update_record,
    delete_record,
)


class TestApplication(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.conn = sqlite3.connect(":memory:")

        create_user_table(self.conn)

        sample = pd.DataFrame([
            {
                "name": "Python",
                "language": "Python",
                "stargazers_count": 100,
                "forks_count": 20,
                "open_issues_count": 5,
                "size": 1000,
                "created_at": "2020-01-01",
            }
        ])

        sample.to_sql("records", self.conn, index=False)

    def tearDown(self):
        self.conn.close()
        self.temp_dir.cleanup()

    def test_user_table_created(self):
        result = self.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='users'"
        ).fetchone()
        self.assertIsNotNone(result)

    def test_register_user(self):
        success, message = register_user(self.conn, "rayyan", "Password123")
        self.assertTrue(success)

    def test_password_is_hashed(self):
        register_user(self.conn, "rayyan", "Password123")
        user = get_user(self.conn, "rayyan")
        self.assertNotEqual(user[2], b"Password123")

    def test_login_success(self):
        register_user(self.conn, "rayyan", "Password123")
        success, message = login_user(self.conn, "rayyan", "Password123")
        self.assertTrue(success)

    def test_login_wrong_password(self):
        register_user(self.conn, "rayyan", "Password123")
        success, message = login_user(self.conn, "rayyan", "WrongPassword")
        self.assertFalse(success)

    def test_duplicate_username(self):
        register_user(self.conn, "rayyan", "Password123")
        success, message = register_user(self.conn, "RAYYAN", "Password456")
        self.assertFalse(success)

    def test_invalid_username(self):
        success, message = register_user(self.conn, "", "Password123")
        self.assertFalse(success)

    def test_short_password(self):
        success, message = register_user(self.conn, "rayyan", "short")
        self.assertFalse(success)

    def test_count_records(self):
        self.assertEqual(count_records(self.conn), 1)

    def test_add_search_update_delete_record(self):
        add_record(self.conn, {
            "name": "Django",
            "language": "Python",
            "stargazers_count": 50,
            "forks_count": 10,
            "open_issues_count": 2,
            "size": 500,
            "created_at": "2021-01-01",
        })

        self.assertEqual(count_records(self.conn), 2)

        result = search_records(self.conn, "name", "Django")
        self.assertEqual(len(result), 1)

        row_id = get_all_records(self.conn).iloc[1]["row_id"]
        update_record(self.conn, int(row_id), "name", "Django Updated")

        result = search_records(self.conn, "name", "Django Updated")
        self.assertEqual(len(result), 1)

        delete_record(self.conn, int(row_id))
        self.assertEqual(count_records(self.conn), 1)

    def test_invalid_column_rejected(self):
        with self.assertRaises(ValueError):
            search_records(self.conn, "invalid_column", "test")

    def test_load_csv(self):
        csv_path = Path(self.temp_dir.name) / "sample.csv"

        pd.DataFrame([
            {
                "name": "Flask",
                "language": "Python",
                "stargazers_count": 25,
                "forks_count": 5,
                "open_issues_count": 1,
                "size": 200,
                "created_at": "2022-01-01",
            }
        ]).to_csv(csv_path, index=False)

        loaded = load_csv(self.conn, csv_path)
        self.assertEqual(loaded, 1)
        self.assertEqual(count_records(self.conn), 1)


if __name__ == "__main__":
    unittest.main()
