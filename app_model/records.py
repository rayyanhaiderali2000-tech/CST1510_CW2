"""
records.py - Load and manage repository records in SQLite.
"""

import pandas as pd

TABLE = "records"


def load_csv(conn, csv_path):
    df = pd.read_csv(csv_path)
    df.to_sql(TABLE, conn, if_exists="replace", index=False)
    return len(df)


def get_columns(conn):
    cur = conn.execute(f"SELECT * FROM {TABLE} LIMIT 0")
    return [description[0] for description in cur.description]


def get_all_records(conn):
    return pd.read_sql(f"SELECT rowid AS row_id, * FROM {TABLE}", conn)


def count_records(conn):
    return conn.execute(
        f"SELECT COUNT(*) FROM {TABLE}"
    ).fetchone()[0]


def _check_column(conn, column):
    if column not in get_columns(conn):
        raise ValueError(f"Unknown column: {column}")


def search_records(conn, column, value):
    _check_column(conn, column)
    return pd.read_sql(
        f'SELECT * FROM {TABLE} WHERE "{column}" = ?',
        conn,
        params=(value,)
    )


def add_record(conn, data):
    columns = list(data.keys())

    for column in columns:
        _check_column(conn, column)

    column_names = ", ".join(f'"{column}"' for column in columns)
    placeholders = ", ".join("?" for _ in columns)

    conn.execute(
        f"INSERT INTO {TABLE} ({column_names}) VALUES ({placeholders})",
        tuple(data.values())
    )
    conn.commit()


def update_record(conn, row_id, column, value):
    _check_column(conn, column)
    conn.execute(
        f'UPDATE {TABLE} SET "{column}" = ? WHERE rowid = ?',
        (value, row_id)
    )
    conn.commit()


def delete_record(conn, row_id):
    conn.execute(
        f"DELETE FROM {TABLE} WHERE rowid = ?",
        (row_id,)
    )
    conn.commit()
