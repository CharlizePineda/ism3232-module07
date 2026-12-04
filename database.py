import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_rentals(db_file, rental_id):
    """Find one rental by its exact ID or return None."""
    return query_one(db_file, "SELECT * from rentals WHERE rental_id = ?", (rental_id,))


def search_rentals(db_file, keyword):
    """Find rentals whose name, description, or category contains a keyword."""
    pattern = f"%{keyword}%"
    return query_all(
        db_file,
        """SELECT * FROM rentals
        WHERE item_name LIKE ? OR description LIKE ? OR category LIKE ?
        ORDER BY item_name""",
        (pattern, pattern, pattern),
    )


def find_quote(db_file, quote_id):
    """Find one quote by its exact ID, or return None."""
    return query_one(db_file, "SELECT * from quotes WHERE quote_id = ?", (quote_id,))


def quote_items(db_file, quote_id):
    """Return the rental items attached to a quote"""
    return query_all(
        db_file,
        """SELECT qi.quote_item_id, qi.quote_id, qi.rental_id, r.item_name,
                qi.quantity, qi.unit_price, (qi.quantity* qi.unit_price) AS line_total
            FROM quote_items AS qi
            JOIN rentals AS r ON r.rental_id = qi.rental_id
            WHERE qi.quote_id = ?
            ORDER BY qi.quote_item_id""",
        (quote_id,),
    )


def add_change_request(db_file, quote_id, change_type, new_value):
    """File a staff-review request and return its generated request number."""
    return change(
        db_file,
        """INSERT INTO change_requests (quote_id, change_type, new_value, status)
        VALUES (?, ?, ?, 'waiting')""",
        (quote_id, change_type, str(new_value)),
    )


def find_request(db_file, number):
    """Find one change request by its number, or return None."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_request(db_file):
    """Return all change requests waiting for staff review."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = 'waiting' ORDER BY number",
    )


def approve_request(db_file, number):
    """Apply a waiting date/count request once, then mark it approved."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    quote_id = request["quote_id"]
    if request["change_type"] == "event date":
        sql = "UPDATE quotes SET event_date = ? WHERE quote_id = ?"
    elif request["change_type"] == "guest count":
        sql = "UPDATE quotes SET guest_count = ? WHERE quote_id = ?"
    else:
        return f"Request {number} has an unsupported change type."

    conn = sqlite3.connect(db_file)
    try:
        conn.execute(sql, (request["new_value"], quote_id))
        conn.execute(
            "UPDATE change_requests SET status = 'approved' WHERE number = ?",
            (number,),
        )
        conn.commit()
    finally:
        conn.close()
    return f"Request {number} approved."


def reject_request(db_file, number):
    """Reject a waiting request without changing the quote."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request{number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE change_requests SET status = 'rejected' WHERE number = ?",
        (number,),
    )
    return f"Request {number} rejected."


def all_quotes(db_file):
    """Return all quotes for the staff view."""
    return query_all(db_file, "SELECT * FROM quotes ORDER BY quote_id")

def status_report(db_file):
    """Return how many quotes have each status."""
    sql = (
        "SELECT status, COUNT(*) AS quotes FROM quotes GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)

def set_rental_quantity(db_file, rental_id, quantity):
    """Set the available quantity for one rental product."""
    change(db_file, "UPDATE rentals SET quantity_available = ? WHERE rental_id = ?", (quantity, rental_id))

def rental_choices(db_file):
    """Return a list of rental items for a dropdown menu."""
    return query_all(db_file, "SELECT rental_id, item_name FROM rentals ORDER BY item_name")


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS quote_items")
    conn.execute("DROP TABLE IF EXISTS rentals")
    conn.execute("DROP TABLE IF EXISTS quotes")
    conn.commit()
    conn.close()
    create_tables(db_file)