from flask import Flask, request, jsonify, send_from_directory
import mysql.connector
import os
import bcrypt
import jwt
from datetime import datetime, timedelta

app = Flask(__name__, static_folder="static", static_url_path="")
SECRET_KEY = os.getenv("SECRET_KEY", "super-secret")

# =============================
# Base DB
# =============================
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "inpulse_app")
DB_PASS = os.getenv("DB_PASS", "")
DB_NAME = os.getenv("DB_NAME", "inpulse")

def get_db():
    return mysql.connector.connect(
        host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME
    )

# =============================
# Auth
# =============================
@app.route("/register", methods=["POST"])
def register():
    data = request.json
    email = data["email"]
    password = data["password"].encode("utf-8")
    hashed = bcrypt.hashpw(password, bcrypt.gensalt()).decode("utf-8")

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO clients (email, password_hash, full_name) VALUES (%s, %s, %s)",
        (email, hashed, data.get("full_name"))
    )
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": "✅ Compte créé avec succès"})

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data["email"]
    password = data["password"].encode("utf-8")

    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM clients WHERE email=%s", (email,))
    user = cur.fetchone()
    cur.close()
    conn.close()

    if user and bcrypt.checkpw(password, user["password_hash"].encode("utf-8")):
        return jsonify({"message": "✅ Connexion réussie", "client_id": user["client_id"]})
    return jsonify({"message": "❌ Email ou mot de passe incorrect"}), 401

# =============================
# Commandes
# =============================

@app.route("/orders/<int:client_id>", methods=["GET"])
def get_orders(client_id):
    ...

@app.route("/order/create", methods=["POST"])
def create_order():
    ...

@app.route("/orders/history/<int:client_id>", methods=["GET"])
def orders_history(client_id):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT o.order_id, o.order_date, o.delivery_slot, o.total_amount, o.status,
               GROUP_CONCAT(CONCAT(oi.menu_item, ' x', oi.quantity) SEPARATOR ', ') AS items
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.client_id = %s
        GROUP BY o.order_id
        ORDER BY o.order_date DESC
    """, (client_id,))
    history = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(history)


# =============================
# Fidélité
# =============================
@app.route("/loyalty/<int:client_id>", methods=["GET"])
def get_loyalty(client_id):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT points FROM loyalty_points WHERE client_id = %s", (client_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return jsonify({"points": row["points"] if row else 0})

# =============================
# Serveur frontend React
# =============================
@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path):
    if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, "index.html")

# =============================
# Run server
# =============================
if __name__ == "__main__":
    print("📌 Routes disponibles :")
    for rule in app.url_map.iter_rules():
        print(rule, rule.methods)

    app.run(debug=True, host="0.0.0.0", port=5000)
