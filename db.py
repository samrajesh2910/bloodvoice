"""SQLite storage: volunteers, requests and alerts."""
import os
import secrets
import sqlite3
from contextlib import closing
from datetime import date

SCHEMA = """
CREATE TABLE IF NOT EXISTS volunteers (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, sex TEXT NOT NULL, age INTEGER NOT NULL,
  weight_kg REAL NOT NULL, blood_group TEXT NOT NULL, last_donation TEXT,
  medical_ok INTEGER NOT NULL, area TEXT NOT NULL, lat REAL NOT NULL, lon REAL NOT NULL,
  language TEXT NOT NULL, topic TEXT, active INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS requests (
  id INTEGER PRIMARY KEY, blood_group TEXT NOT NULL, units INTEGER NOT NULL, component TEXT NOT NULL,
  hospital TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'open', created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS alerts (
  request_id INTEGER NOT NULL, volunteer_id INTEGER NOT NULL, token TEXT UNIQUE NOT NULL,
  km REAL, delivery TEXT NOT NULL, reply TEXT, PRIMARY KEY (request_id, volunteer_id));
"""


def _run(sql, args=()):
    with closing(sqlite3.connect(os.environ.get("DB_PATH", "data/app.db"))) as con:
        con.row_factory = sqlite3.Row
        con.executescript(SCHEMA)
        with con:
            cur = con.execute(sql, args)
            return [dict(r) for r in cur.fetchall()] if cur.description else cur.lastrowid


def _insert(table, row):
    cols = ", ".join(row)
    return _run(f"INSERT INTO {table} ({cols}) VALUES ({', '.join('?' * len(row))})", tuple(row.values()))


def add_volunteer(**row):
    return _insert("volunteers", row)


def volunteers():
    return _run("SELECT * FROM volunteers")


def add_request(blood_group, units, component, hospital):
    return _insert("requests", dict(blood_group=blood_group, units=units, component=component, hospital=hospital))


def requests():
    return _run("SELECT * FROM requests ORDER BY id DESC")


def get_request(request_id):
    rows = _run("SELECT * FROM requests WHERE id = ?", (request_id,))
    return rows[0] if rows else None


def new_token():
    return secrets.token_urlsafe(16)


def add_alert(request_id, volunteer_id, token, km, delivery):
    return _insert("alerts", dict(request_id=request_id, volunteer_id=volunteer_id, token=token,
                                  km=km, delivery=delivery))


def alerts(request_id):
    return _run("SELECT a.*, v.name, v.blood_group FROM alerts a JOIN volunteers v ON v.id = a.volunteer_id "
                "WHERE request_id = ? ORDER BY km", (request_id,))


def get_alert(token):
    rows = _run("SELECT a.*, v.language FROM alerts a JOIN volunteers v ON v.id = a.volunteer_id "
                "WHERE token = ?", (token,))
    return rows[0] if rows else None


def set_reply(token, reply):
    _run("UPDATE alerts SET reply = ? WHERE token = ?", (reply, token))


def mark_donated(alert):
    """Record the donation, which stops new alerts to this person until their gap has passed."""
    set_reply(alert["token"], "donated")
    _run("UPDATE volunteers SET last_donation = ? WHERE id = ?", (date.today().isoformat(), alert["volunteer_id"]))
    done = sum(a["reply"] == "donated" for a in alerts(alert["request_id"]))
    if done >= get_request(alert["request_id"])["units"]:
        _run("UPDATE requests SET status = 'closed' WHERE id = ?", (alert["request_id"],))
