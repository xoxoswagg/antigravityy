"""
============================================================
  VIRAT'S CAFE — Flask Backend API
  Author : Antigravity
  Stack  : Python 3.x · Flask · MySQL (mysql-connector-python)
  Run    : python app.py
  Base   : http://localhost:5000/api
============================================================
"""

import os
import re
from datetime import datetime
from dotenv import load_dotenv
from flask import Flask, request, jsonify, abort
from flask_cors import CORS
import mysql.connector
from mysql.connector import pooling, Error

# ── Load .env ────────────────────────────────────────────────
load_dotenv()

# ── Flask App ────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "virats_cafe_secret_2024")

# Allow requests from any origin (adjust in production)
CORS(app, resources={r"/api/*": {"origins": "*"}})


# ============================================================
#  DATABASE CONNECTION POOL
# ============================================================
DB_CONFIG = {
    "host":     os.getenv("DB_HOST", "localhost"),
    "port":     int(os.getenv("DB_PORT", 3306)),
    "user":     os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "virats_cafe"),
    "charset":  "utf8mb4",
    "autocommit": True,
}

try:
    connection_pool = pooling.MySQLConnectionPool(
        pool_name="cafe_pool",
        pool_size=5,
        **DB_CONFIG
    )
    print("✅  MySQL connection pool created successfully!")
except Error as e:
    print(f"❌  MySQL pool creation failed: {e}")
    connection_pool = None


def get_db():
    """Borrow a connection from the pool; raises 503 on failure."""
    if connection_pool is None:
        abort(503, description="Database unavailable. Check your .env settings.")
    try:
        return connection_pool.get_connection()
    except Error as e:
        abort(503, description=f"DB connection error: {e}")


def execute_query(sql: str, params: tuple = (), fetch: str = "none"):
    """
    Helper to run a query and return results.
    fetch = 'one' | 'all' | 'none'
    Returns last-insert-id for INSERT when fetch='none'.
    """
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(sql, params)
        if fetch == "all":
            return cursor.fetchall()
        elif fetch == "one":
            return cursor.fetchone()
        else:
            return cursor.lastrowid
    except Error as e:
        abort(500, description=f"Query error: {e}")
    finally:
        cursor.close()
        conn.close()


# ============================================================
#  HELPERS
# ============================================================
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[\d\s\+\-\(\)]{7,20}$")


def bad_request(msg: str):
    return jsonify({"success": False, "error": msg}), 400


def success(data=None, message="OK", status=200):
    body = {"success": True, "message": message}
    if data is not None:
        body["data"] = data
    return jsonify(body), status


# ============================================================
#  HEALTH CHECK
# ============================================================
@app.route("/api/health", methods=["GET"])
def health():
    """Quick endpoint to check if the server is alive."""
    try:
        now = execute_query("SELECT NOW() AS ts", fetch="one")
        return success({"db_time": str(now["ts"])}, "Server is healthy!")
    except Exception:
        return jsonify({"success": False, "error": "DB offline"}), 503


# ============================================================
#  MENU  ── GET /api/menu
#          GET /api/menu?category=coffee
# ============================================================
@app.route("/api/menu", methods=["GET"])
def get_menu():
    """Return all available menu items, optionally filtered by category."""
    category = request.args.get("category", "").strip().lower()
    valid_cats = {"coffee", "tea", "food", "desserts"}

    if category and category not in valid_cats:
        return bad_request(f"Invalid category. Must be one of: {', '.join(valid_cats)}")

    if category:
        rows = execute_query(
            "SELECT * FROM menu_items WHERE category = %s AND is_available = 1 ORDER BY id",
            (category,), fetch="all"
        )
    else:
        rows = execute_query(
            "SELECT * FROM menu_items WHERE is_available = 1 ORDER BY category, id",
            fetch="all"
        )

    # Convert Decimal to float for JSON serialisation
    for row in rows:
        row["price"] = float(row["price"])

    return success(rows, f"Found {len(rows)} item(s)")


# ── GET single item
@app.route("/api/menu/<int:item_id>", methods=["GET"])
def get_menu_item(item_id):
    row = execute_query(
        "SELECT * FROM menu_items WHERE id = %s AND is_available = 1",
        (item_id,), fetch="one"
    )
    if not row:
        abort(404, description="Menu item not found")
    row["price"] = float(row["price"])
    return success(row)


# ============================================================
#  RESERVATIONS  ── POST /api/reservations
#                   GET  /api/reservations   (admin)
# ============================================================
@app.route("/api/reservations", methods=["POST"])
def create_reservation():
    """
    Book a table.
    Body (JSON):
      full_name*, email*, phone, guests, preferred_date, special_requests
    """
    body = request.get_json(silent=True) or {}

    # ── Validate required fields
    full_name = (body.get("full_name") or body.get("name") or "").strip()
    email     = (body.get("email") or "").strip().lower()

    if not full_name:
        return bad_request("full_name is required.")
    if not email or not EMAIL_RE.match(email):
        return bad_request("A valid email address is required.")

    # ── Optional fields
    phone    = (body.get("phone") or "").strip() or None
    if phone and not PHONE_RE.match(phone):
        return bad_request("Phone number looks invalid.")

    guests   = (body.get("guests") or "").strip() or None
    special  = (body.get("special_requests") or body.get("message") or "").strip() or None

    # Parse preferred_date (ISO 8601 or 'YYYY-MM-DDTHH:MM')
    pref_date = None
    raw_date  = body.get("preferred_date") or body.get("date") or ""
    if raw_date:
        try:
            pref_date = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
        except ValueError:
            return bad_request("preferred_date must be ISO 8601 format, e.g. '2026-04-01T19:00'.")

    # ── Insert
    new_id = execute_query(
        """INSERT INTO reservations
           (full_name, email, phone, guests, preferred_date, special_requests)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (full_name, email, phone, guests, pref_date, special)
    )

    reservation = execute_query(
        "SELECT * FROM reservations WHERE id = %s", (new_id,), fetch="one"
    )
    reservation["preferred_date"] = (
        str(reservation["preferred_date"]) if reservation["preferred_date"] else None
    )
    reservation["created_at"] = str(reservation["created_at"])

    return success(reservation, "🎉 Your table has been reserved!", status=201)


@app.route("/api/reservations", methods=["GET"])
def list_reservations():
    """List all reservations (admin use). Filter by ?status=pending"""
    status_filter = request.args.get("status", "").strip()
    valid_statuses = {"pending", "confirmed", "cancelled"}

    if status_filter and status_filter not in valid_statuses:
        return bad_request(f"Invalid status. Choose from: {', '.join(valid_statuses)}")

    if status_filter:
        rows = execute_query(
            "SELECT * FROM reservations WHERE status = %s ORDER BY created_at DESC",
            (status_filter,), fetch="all"
        )
    else:
        rows = execute_query(
            "SELECT * FROM reservations ORDER BY created_at DESC",
            fetch="all"
        )

    for r in rows:
        r["preferred_date"] = str(r["preferred_date"]) if r["preferred_date"] else None
        r["created_at"]     = str(r["created_at"])

    return success(rows, f"{len(rows)} reservation(s) found")


# ── Update reservation status
@app.route("/api/reservations/<int:res_id>", methods=["PATCH"])
def update_reservation_status(res_id):
    """Update status: confirmed | cancelled | pending"""
    body   = request.get_json(silent=True) or {}
    status = (body.get("status") or "").strip().lower()
    valid  = {"pending", "confirmed", "cancelled"}

    if status not in valid:
        return bad_request(f"status must be one of: {', '.join(valid)}")

    execute_query(
        "UPDATE reservations SET status = %s WHERE id = %s",
        (status, res_id)
    )

    row = execute_query("SELECT * FROM reservations WHERE id = %s", (res_id,), fetch="one")
    if not row:
        abort(404, description="Reservation not found")

    row["preferred_date"] = str(row["preferred_date"]) if row["preferred_date"] else None
    row["created_at"]     = str(row["created_at"])
    return success(row, f"Reservation #{res_id} marked as '{status}'")


# ============================================================
#  ORDERS  ── POST /api/orders
#             GET  /api/orders
# ============================================================
@app.route("/api/orders", methods=["POST"])
def place_order():
    """
    Place an order.
    Body (JSON):
      customer_name, customer_email,
      items: [ { name, price, quantity }, ... ]
    """
    body  = request.get_json(silent=True) or {}
    items = body.get("items") or []

    if not items or not isinstance(items, list):
        return bad_request("items array is required and must not be empty.")

    customer_name  = (body.get("customer_name")  or "Guest").strip()
    customer_email = (body.get("customer_email") or "").strip().lower() or None

    if customer_email and not EMAIL_RE.match(customer_email):
        return bad_request("A valid customer_email is required if provided.")

    # Validate items
    total = 0.0
    sanitised_items = []
    for idx, itm in enumerate(items):
        name  = (str(itm.get("name")  or "")).strip()
        price = itm.get("price")
        qty   = int(itm.get("quantity") or 1)

        if not name:
            return bad_request(f"Item at index {idx} is missing 'name'.")
        try:
            price = float(price)
            if price < 0:
                raise ValueError
        except (TypeError, ValueError):
            return bad_request(f"Item '{name}' has an invalid price.")
        if qty < 1:
            return bad_request(f"Item '{name}' quantity must be ≥ 1.")

        total += price * qty
        sanitised_items.append((name, price, qty))

    # Insert order header
    order_id = execute_query(
        "INSERT INTO orders (customer_name, customer_email, total_amount) VALUES (%s, %s, %s)",
        (customer_name, customer_email, round(total, 2))
    )

    # Insert line items
    for name, price, qty in sanitised_items:
        execute_query(
            "INSERT INTO order_items (order_id, item_name, item_price, quantity) VALUES (%s,%s,%s,%s)",
            (order_id, name, price, qty)
        )

    order = execute_query("SELECT * FROM orders WHERE id = %s", (order_id,), fetch="one")
    order_items = execute_query(
        "SELECT * FROM order_items WHERE order_id = %s", (order_id,), fetch="all"
    )

    order["total_amount"] = float(order["total_amount"])
    order["created_at"]   = str(order["created_at"])
    for oi in order_items:
        oi["item_price"] = float(oi["item_price"])

    result = {**order, "items": order_items}
    return success(result, f"Order #{order_id} placed! Total: ₹{total:.2f}", status=201)


@app.route("/api/orders", methods=["GET"])
def list_orders():
    """List all orders with their items."""
    status_filter = request.args.get("status", "").strip()
    valid_statuses = {"placed", "preparing", "ready", "delivered", "cancelled"}

    query  = "SELECT * FROM orders"
    params = ()
    if status_filter:
        if status_filter not in valid_statuses:
            return bad_request(f"Invalid status. Choose from: {', '.join(valid_statuses)}")
        query  += " WHERE status = %s"
        params  = (status_filter,)
    query += " ORDER BY created_at DESC"

    orders = execute_query(query, params, fetch="all")
    for ord_ in orders:
        ord_["total_amount"] = float(ord_["total_amount"])
        ord_["created_at"]   = str(ord_["created_at"])
        ord_["items"] = execute_query(
            "SELECT * FROM order_items WHERE order_id = %s", (ord_["id"],), fetch="all"
        )
        for oi in ord_["items"]:
            oi["item_price"] = float(oi["item_price"])

    return success(orders, f"{len(orders)} order(s) found")


# ── Update order status
@app.route("/api/orders/<int:order_id>", methods=["PATCH"])
def update_order_status(order_id):
    body   = request.get_json(silent=True) or {}
    status = (body.get("status") or "").strip().lower()
    valid  = {"placed", "preparing", "ready", "delivered", "cancelled"}

    if status not in valid:
        return bad_request(f"status must be one of: {', '.join(valid)}")

    execute_query("UPDATE orders SET status = %s WHERE id = %s", (status, order_id))
    row = execute_query("SELECT * FROM orders WHERE id = %s", (order_id,), fetch="one")
    if not row:
        abort(404, description="Order not found")
    row["total_amount"] = float(row["total_amount"])
    row["created_at"]   = str(row["created_at"])
    return success(row, f"Order #{order_id} updated to '{status}'")


# ============================================================
#  CONTACT MESSAGES  ── POST /api/contact
# ============================================================
@app.route("/api/contact", methods=["POST"])
def send_contact():
    """
    Save a contact message.
    Body: { full_name, email, message }
    """
    body      = request.get_json(silent=True) or {}
    full_name = (body.get("full_name") or body.get("name") or "").strip()
    email     = (body.get("email") or "").strip().lower()
    message   = (body.get("message") or "").strip()

    if not full_name:
        return bad_request("full_name is required.")
    if not email or not EMAIL_RE.match(email):
        return bad_request("A valid email is required.")
    if not message:
        return bad_request("message cannot be empty.")

    new_id = execute_query(
        "INSERT INTO contact_messages (full_name, email, message) VALUES (%s, %s, %s)",
        (full_name, email, message)
    )
    return success({"id": new_id}, "Message received! We'll get back to you soon.", status=201)


# ============================================================
#  GLOBAL ERROR HANDLERS
# ============================================================
@app.errorhandler(400)
def bad_req(e):
    return jsonify({"success": False, "error": str(e.description)}), 400

@app.errorhandler(404)
def not_found(e):
    return jsonify({"success": False, "error": str(e.description)}), 404

@app.errorhandler(500)
def server_err(e):
    return jsonify({"success": False, "error": str(e.description)}), 500

@app.errorhandler(503)
def service_unavailable(e):
    return jsonify({"success": False, "error": str(e.description)}), 503


# ============================================================
#  ENTRY POINT
# ============================================================
if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", 5000))
    debug = os.getenv("FLASK_ENV", "development") == "development"
    print(f"☕  Virat's Cafe API running on http://localhost:{port}/api")
    app.run(host="0.0.0.0", port=port, debug=debug)
