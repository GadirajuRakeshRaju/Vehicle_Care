"""SQLite storage. Every read and write is scoped to the logged-in user."""
import hashlib
import hmac
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(os.environ.get("VEHICLE_DB", Path(__file__).with_name("vehicle_care.db")))

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL COLLATE NOCASE,
    salt BLOB NOT NULL, pw_hash BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS vehicles(
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name TEXT NOT NULL, kind TEXT NOT NULL, reg_no TEXT, fuel_type TEXT,
    start_odo REAL NOT NULL DEFAULT 0, drop_pct REAL NOT NULL DEFAULT 15);
CREATE TABLE IF NOT EXISTS fuel(
    id INTEGER PRIMARY KEY, vehicle_id INTEGER NOT NULL REFERENCES vehicles(id) ON DELETE CASCADE,
    date TEXT NOT NULL, odometer REAL NOT NULL, litres REAL NOT NULL CHECK(litres > 0),
    cost REAL NOT NULL CHECK(cost >= 0), full_tank INTEGER NOT NULL DEFAULT 1,
    missed INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS services(
    id INTEGER PRIMARY KEY, vehicle_id INTEGER NOT NULL REFERENCES vehicles(id) ON DELETE CASCADE,
    date TEXT NOT NULL, title TEXT NOT NULL, odometer REAL NOT NULL,
    cost REAL NOT NULL DEFAULT 0, notes TEXT);
CREATE TABLE IF NOT EXISTS reminders(
    id INTEGER PRIMARY KEY, vehicle_id INTEGER NOT NULL REFERENCES vehicles(id) ON DELETE CASCADE,
    title TEXT NOT NULL, due_km REAL, due_date TEXT, every_km REAL, every_months INTEGER);
CREATE TABLE IF NOT EXISTS documents(
    id INTEGER PRIMARY KEY, vehicle_id INTEGER NOT NULL REFERENCES vehicles(id) ON DELETE CASCADE,
    doc_type TEXT NOT NULL, number TEXT, issue_date TEXT NOT NULL,
    expiry_date TEXT NOT NULL, cost REAL NOT NULL DEFAULT 0);
"""

CHILD_TABLES = ("fuel", "services", "reminders", "documents")


@contextmanager
def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    try:
        with con:
            yield con
    finally:
        con.close()


def init():
    with connect() as con:
        con.executescript(SCHEMA)


# ---------- accounts ----------
def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)


def create_user(username, password):
    """Return (user_id, error_message)."""
    username = username.strip()
    if len(username) < 3:
        return None, "Username needs at least 3 characters."
    if len(password) < 6:
        return None, "Password needs at least 6 characters."
    salt = os.urandom(16)
    try:
        with connect() as con:
            cur = con.execute("INSERT INTO users(username,salt,pw_hash) VALUES(?,?,?)",
                              (username, salt, _hash(password, salt)))
            return cur.lastrowid, None
    except sqlite3.IntegrityError:
        return None, "That username is taken. Pick another one."


def verify_user(username, password):
    with connect() as con:
        row = con.execute("SELECT * FROM users WHERE username=?", (username.strip(),)).fetchone()
    if row and hmac.compare_digest(row["pw_hash"], _hash(password, row["salt"])):
        return {"id": row["id"], "username": row["username"]}
    return None


# ---------- vehicles ----------
def vehicles(user_id):
    with connect() as con:
        return [dict(r) for r in con.execute(
            "SELECT * FROM vehicles WHERE user_id=? ORDER BY id", (user_id,))]


def add_vehicle(user_id, **v):
    cols = ",".join(["user_id", *v])
    marks = ",".join("?" * (len(v) + 1))
    with connect() as con:
        return con.execute(f"INSERT INTO vehicles({cols}) VALUES({marks})",
                           (user_id, *v.values())).lastrowid


def update_vehicle(user_id, vehicle_id, **v):
    sets = ",".join(f"{k}=?" for k in v)
    with connect() as con:
        con.execute(f"UPDATE vehicles SET {sets} WHERE id=? AND user_id=?",
                    (*v.values(), vehicle_id, user_id))


def delete_vehicle(user_id, vehicle_id):
    with connect() as con:
        con.execute("DELETE FROM vehicles WHERE id=? AND user_id=?", (vehicle_id, user_id))


# ---------- records belonging to a vehicle ----------
def _check(con, table, user_id, vehicle_id):
    if table not in CHILD_TABLES:
        raise ValueError("unknown table")
    if not con.execute("SELECT 1 FROM vehicles WHERE id=? AND user_id=?",
                       (vehicle_id, user_id)).fetchone():
        raise PermissionError("vehicle does not belong to this user")


def rows(table, user_id, vehicle_id):
    with connect() as con:
        _check(con, table, user_id, vehicle_id)
        return [dict(r) for r in con.execute(
            f"SELECT * FROM {table} WHERE vehicle_id=? ORDER BY id", (vehicle_id,))]


def add(table, user_id, vehicle_id, **v):
    with connect() as con:
        _check(con, table, user_id, vehicle_id)
        cols = ",".join(["vehicle_id", *v])
        marks = ",".join("?" * (len(v) + 1))
        return con.execute(f"INSERT INTO {table}({cols}) VALUES({marks})",
                           (vehicle_id, *v.values())).lastrowid


def delete(table, user_id, vehicle_id, row_id):
    with connect() as con:
        _check(con, table, user_id, vehicle_id)
        con.execute(f"DELETE FROM {table} WHERE id=? AND vehicle_id=?", (row_id, vehicle_id))
