"""SQLite storage. Spoken or typed words are never saved, only the confirmed request details."""
import os
import secrets
import sqlite3
from contextlib import closing

SCHEMA = """
CREATE TABLE IF NOT EXISTS volunteers (
  id INTEGER PRIMARY KEY, token TEXT UNIQUE NOT NULL, name TEXT NOT NULL, sex TEXT NOT NULL, age INTEGER NOT NULL,
  weight_kg REAL NOT NULL, blood_group TEXT NOT NULL, last_donation TEXT, medical_ok INTEGER NOT NULL,
  area TEXT NOT NULL, lat REAL NOT NULL, lon REAL NOT NULL, language TEXT NOT NULL, topic TEXT,
  status TEXT NOT NULL DEFAULT 'pending',  -- pending until they accept, then on or off
  checked_in TEXT, asked_on TEXT);
CREATE TABLE IF NOT EXISTS requests (
  id INTEGER PRIMARY KEY, token TEXT UNIQUE NOT NULL, topic TEXT, language TEXT NOT NULL,
  blood_group TEXT NOT NULL, units INTEGER NOT NULL, component TEXT NOT NULL, hospital TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'open', closed_on TEXT, area TEXT, needed TEXT);
CREATE TABLE IF NOT EXISTS alerts (
  id INTEGER PRIMARY KEY, request_id INTEGER NOT NULL, volunteer_id INTEGER NOT NULL, token TEXT UNIQUE NOT NULL,
  km REAL, delivery TEXT, reply TEXT,      -- yes, no or donated
  donated_on TEXT, care_day INTEGER, UNIQUE (request_id, volunteer_id));
CREATE TABLE IF NOT EXISTS messages (
  id INTEGER PRIMARY KEY, sent_on TEXT NOT NULL, kind TEXT NOT NULL, volunteer_id INTEGER, request_id INTEGER,
  title TEXT NOT NULL, body TEXT NOT NULL, delivery TEXT NOT NULL);
"""


def run(sql, args=()):
    with closing(sqlite3.connect(os.environ.get("DB_PATH", "data/bloodvoice.db"))) as con:
        con.row_factory = sqlite3.Row
        con.executescript(SCHEMA)
        have = {row["name"] for row in con.execute("PRAGMA table_info(requests)")}
        for column in {"area", "needed"} - have:  # a database made by an earlier version
            con.execute(f"ALTER TABLE requests ADD COLUMN {column} TEXT")
        with con:
            cur = con.execute(sql, args)
            return [dict(r) for r in cur.fetchall()] if cur.description else cur.lastrowid


def insert(table, **row):
    return run(f"INSERT INTO {table} ({', '.join(row)}) VALUES ({', '.join('?' * len(row))})", tuple(row.values()))


def update(table, row_id, **row):
    run(f"UPDATE {table} SET {', '.join(k + ' = ?' for k in row)} WHERE id = ?", (*row.values(), row_id))


def one(table, column, value):
    rows = run(f"SELECT * FROM {table} WHERE {column} = ?", (value,))
    return rows[0] if rows else None


def new_token():
    return secrets.token_urlsafe(16)


def new_topic():
    return "bloodvoice-" + secrets.token_hex(10)


def add_volunteer(**row):
    return insert("volunteers", **{"token": new_token(), **row})


def volunteers():
    return run("SELECT * FROM volunteers")


def add_request(blood_group, units, component, hospital, language="en-IN", area=None, needed=None):
    return insert("requests", token=new_token(), topic=new_topic(), language=language, blood_group=blood_group,
                  units=units, component=component, hospital=hospital, area=area, needed=needed)


def requests():
    return run("SELECT * FROM requests ORDER BY id DESC")


def get_request(request_id):
    return one("requests", "id", request_id)


def alerts(request_id):
    return run("SELECT a.*, v.name, v.blood_group FROM alerts a "
               "LEFT JOIN volunteers v ON v.id = a.volunteer_id WHERE request_id = ? ORDER BY km", (request_id,))


def counts(request_id):
    """(alerted, coming, donated)"""
    replies = [a["reply"] for a in alerts(request_id)]
    return len(replies), replies.count("yes"), replies.count("donated")


def delete_volunteer(volunteer_id):
    run("UPDATE alerts SET reply = 'no' WHERE volunteer_id = ? AND reply = 'yes'", (volunteer_id,))
    run("DELETE FROM messages WHERE volunteer_id = ?", (volunteer_id,))
    run("DELETE FROM volunteers WHERE id = ?", (volunteer_id,))


def delete_closed_before(day):
    old = "SELECT id FROM requests WHERE status = 'closed' AND closed_on < ?"
    run(f"DELETE FROM messages WHERE request_id IN ({old})", (day,))
    run(f"DELETE FROM alerts WHERE request_id IN ({old})", (day,))
    run("DELETE FROM requests WHERE status = 'closed' AND closed_on < ?", (day,))
