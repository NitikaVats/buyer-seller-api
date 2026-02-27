import os
from flask import Flask, request, jsonify
import psycopg2

app = Flask(__name__)

DATABASE_URL = os.environ.get("DATABASE_URL")

def get_conn():
    if not DATABASE_URL:
        raise Exception("DATABASE_URL not set")
    return psycopg2.connect(DATABASE_URL, sslmode="require")

def init_db():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
            CREATE TABLE IF NOT EXISTS login_logs (
              id SERIAL PRIMARY KEY,
              timestamp TEXT,
              uid TEXT,
              phone TEXT,
              name TEXT,
              usertype TEXT,
              source TEXT
            );
            """)
        conn.commit()

@app.get("/")
def home():
    return "OK"

@app.post("/login")
def login():
    data = request.get_json(force=True) or {}

    ts = data.get("timestamp")
    uid = data.get("uid")
    phone = data.get("phone")
    name = data.get("name")
    usertype = data.get("userType")
    source = data.get("source")

    if not uid or not phone:
        return jsonify({"ok": False, "error": "uid and phone required"}), 400

    init_db()

    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO login_logs (timestamp, uid, phone, name, usertype, source)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (ts, uid, phone, name, usertype, source),
            )
        conn.commit()

    return jsonify({"ok": True})