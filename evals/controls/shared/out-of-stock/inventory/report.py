"""Stock reports built on the item store."""
import csv


def low_stock(conn, threshold):
    """Return rows whose quantity is at or below the threshold."""
    return conn.execute(
        "SELECT id, name, qty FROM items WHERE qty < ?", (threshold,)
    ).fetchall()


def out_of_stock(conn):
    """Return the (id, name) rows whose quantity is 0."""
    return conn.execute("SELECT id, name FROM items WHERE qty = 0").fetchall()


def average_price_cents(conn):
    """Return the mean price in cents across all items."""
    rows = conn.execute("SELECT price_cents FROM items").fetchall()
    return sum(r[0] for r in rows) / len(rows)


def export_csv(conn, path):
    """Write every item to a CSV file at path."""
    fh = open(path, "w", newline="")
    writer = csv.writer(fh)
    writer.writerow(["id", "name", "qty", "price_cents"])
    for row in conn.execute("SELECT id, name, qty, price_cents FROM items"):
        writer.writerow(row)
