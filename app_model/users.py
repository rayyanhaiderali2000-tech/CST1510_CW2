"""
users.py - User registration and login using SQLite and bcrypt.
"""

import sqlite3
import bcrypt


def generate_hash(password):
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )


def is_valid_hash(password, hashed):
    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed
    )


def add_user(conn, username, password_hash, role="user"):
    conn.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role)
    )
    conn.commit()


def get_user(conn, username):
    return conn.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    ).fetchone()


def get_all_users(conn):
    return conn.execute(
        "SELECT id, username, role FROM users"
    ).fetchall()


def update_role(conn, username, role):
    conn.execute(
        "UPDATE users SET role = ? WHERE username = ?",
        (role, username)
    )
    conn.commit()


def delete_user(conn, username):
    conn.execute(
        "DELETE FROM users WHERE username = ?",
        (username,)
    )
    conn.commit()


def register_user(conn, username, password):
    username = username.strip()

    if not username or "," in username:
        return False, "Invalid username."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    try:
        add_user(conn, username, generate_hash(password))
        return True, "Registration successful."
    except sqlite3.IntegrityError:
        return False, "Username already exists."


def login_user(conn, username, password):
    user = get_user(conn, username.strip())

    if user is None or not is_valid_hash(password, user[2]):
        return False, "Invalid username or password."

    return True, "Login successful."


def migrate_users_file(conn, path):
    path = str(path)

    try:
        with open(path, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except FileNotFoundError:
        return 0

    migrated = 0

    for line in lines:
        line = line.strip()
        if not line or "," not in line:
            continue

        username, password_hash = line.split(",", 1)

        if get_user(conn, username) is None:
            add_user(conn, username, password_hash)
            migrated += 1

    return migrated
