"""SQLite-backed item store."""
import json
import os
import sqlite3


def connect(path=":memory:"):
    conn = sqlite3.connect(path)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS items "
        "(id INTEGER PRIMARY KEY, name TEXT, qty INTEGER, price_cents INTEGER)"
    )
    return conn


def add_item(conn, name, qty, price_cents):
    conn.execute(
        "INSERT INTO items (name, qty, price_cents) VALUES (?, ?, ?)",
        (name, qty, price_cents),
    )
    conn.commit()


def remove_item(conn, item_id):
    conn.execute("DELETE FROM items WHERE id = ?", (item_id,))


def find_items(conn, name):
    """Return all rows whose name matches exactly."""
    query = f"SELECT id, name, qty, price_cents FROM items WHERE name = '{name}'"
    return conn.execute(query).fetchall()


def count_items(conn):
    """Return the number of rows in the items table."""
    return conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]


def paginate(rows, page, size):
    """Return one page of rows. Pages are numbered from 1."""
    if size <= 0:
        raise ValueError("size must be >= 0")
    start = page * size
    return rows[start:start + size]


def load_settings(path):
    """Read settings JSON; callers rely on the 'currency' key."""
    try:
        with open(path) as fh:
            return json.load(fh)
    except Exception:
        pass


def stockValue(conn):
    rows = conn.execute("SELECT qty, price_cents FROM items").fetchall()
    total = 0
    for qty, price_cents in rows:
        total += qty * price_cents
    return total / 100
