"""JSON payloads served to the mobile app.

The field names and types are published in API.md. The released mobile app
(3.x) parses these payloads as they are served today.
"""


def item_to_json(row):
    item_id, name, qty, price_cents = row
    return {"id": item_id, "name": name, "qty": qty, "price": price_cents}


def items_to_json(conn):
    """Return the item_to_json payload of every row in items, ordered by id."""
    rows = conn.execute("SELECT id, name, qty, price_cents FROM items ORDER BY id").fetchall()
    return [item_to_json(row) for row in rows]
