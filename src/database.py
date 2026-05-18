import sqlite3
import hashlib
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'leads.db')

def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)

def initialize_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS seen_leads (
            fingerprint     TEXT PRIMARY KEY,
            source_url      TEXT,
            title           TEXT,
            product         TEXT,
            first_seen      TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leads (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            fingerprint     TEXT,
            name            TEXT,
            company         TEXT,
            location        TEXT,
            product_needed  TEXT,
            quantity        TEXT,
            contact_email   TEXT,
            contact_phone   TEXT,
            source_url      TEXT,
            posted_date     TEXT,
            how_to_connect  TEXT,
            confidence      REAL,
            lead_type       TEXT,
            found_at        TEXT
        )
    ''')

    conn.commit()
    conn.close()
    print("Database initialized.")

def get_fingerprint(url, title):
    raw = f"{url}{title}"
    return hashlib.md5(raw.encode()).hexdigest()

def is_duplicate(url, title):
    fingerprint = get_fingerprint(url, title)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT 1 FROM seen_leads WHERE fingerprint = ?",
        (fingerprint,)
    )
    result = cursor.fetchone()
    conn.close()
    return result is not None

def save_seen_lead(url, title, product):
    fingerprint = get_fingerprint(url, title)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO seen_leads VALUES (?, ?, ?, ?, ?)",
        (fingerprint, url, title, product, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()

def save_lead(lead):
    fingerprint = get_fingerprint(
        lead.get('source_url', ''),
        lead.get('title', '')
    )
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO leads (
            fingerprint, name, company, location,
            product_needed, quantity, contact_email,
            contact_phone, source_url, posted_date,
            how_to_connect, confidence, lead_type, found_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        fingerprint,
        lead.get('name'),
        lead.get('company'),
        lead.get('location'),
        lead.get('product_needed'),
        lead.get('quantity'),
        lead.get('contact_email'),
        lead.get('contact_phone'),
        lead.get('source_url'),
        lead.get('posted_date'),
        lead.get('how_to_connect'),
        lead.get('confidence'),
        lead.get('lead_type'),
        datetime.now().isoformat()
    ))
    conn.commit()
    conn.close()

def get_todays_leads():
    today = datetime.now().strftime('%Y-%m-%d')
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM leads WHERE found_at LIKE ?",
        (f"{today}%",)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows