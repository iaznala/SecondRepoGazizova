"""Independent SQLite databases for the five MintStay bounded contexts."""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

CONTEXTS = ('identity', 'catalog', 'booking', 'payment', 'testing')
SCHEMAS = {
    'identity': '''
      CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'client', status TEXT NOT NULL DEFAULT 'active', created_at TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, user_id TEXT NOT NULL, created_at TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS hotel_staff (user_id TEXT PRIMARY KEY REFERENCES users(id), hotel_id TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS admin_audit (id TEXT PRIMARY KEY, actor_id TEXT NOT NULL, target_id TEXT NOT NULL, action TEXT NOT NULL, created_at TEXT NOT NULL);
    ''',
    'catalog': '''
      CREATE TABLE IF NOT EXISTS hotels (id TEXT PRIMARY KEY, name TEXT NOT NULL, city TEXT NOT NULL, address TEXT NOT NULL, description TEXT NOT NULL DEFAULT '', rating REAL NOT NULL DEFAULT 0);
      CREATE TABLE IF NOT EXISTS rooms (id TEXT PRIMARY KEY, hotel_id TEXT NOT NULL REFERENCES hotels(id), name TEXT NOT NULL, capacity INTEGER NOT NULL, price_per_night INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'active');
      CREATE TABLE IF NOT EXISTS room_availability (room_id TEXT NOT NULL, date TEXT NOT NULL, is_available INTEGER NOT NULL, source_updated_at TEXT NOT NULL, PRIMARY KEY(room_id,date));
    ''',
    'booking': '''
      CREATE TABLE IF NOT EXISTS bookings (id TEXT PRIMARY KEY, user_id TEXT NOT NULL, hotel_id TEXT NOT NULL, room_id TEXT NOT NULL, check_in TEXT NOT NULL, check_out TEXT NOT NULL, guests INTEGER NOT NULL, total_price INTEGER NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS booking_guests (booking_id TEXT PRIMARY KEY REFERENCES bookings(id), guest_name TEXT NOT NULL, phone TEXT NOT NULL, email TEXT NOT NULL, consent_at TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS status_history (id TEXT PRIMARY KEY, booking_id TEXT NOT NULL, old_status TEXT, new_status TEXT NOT NULL, changed_at TEXT NOT NULL);
    ''',
    'payment': '''
      CREATE TABLE IF NOT EXISTS payments (id TEXT PRIMARY KEY, booking_id TEXT NOT NULL UNIQUE, amount INTEGER NOT NULL, status TEXT NOT NULL, provider_ref TEXT, created_at TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS payment_attempts (id TEXT PRIMARY KEY, payment_id TEXT NOT NULL, result TEXT NOT NULL, created_at TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS refunds (id TEXT PRIMARY KEY, payment_id TEXT NOT NULL, amount INTEGER NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL);
    ''',
    'testing': '''
      CREATE TABLE IF NOT EXISTS test_scenarios (id TEXT PRIMARY KEY, name TEXT NOT NULL, benchmark_seconds REAL NOT NULL);
      CREATE TABLE IF NOT EXISTS test_sessions (id TEXT PRIMARY KEY, tester_code TEXT NOT NULL, scenario_id TEXT NOT NULL, started_at TEXT NOT NULL, finished_at TEXT);
      CREATE TABLE IF NOT EXISTS test_events (id TEXT PRIMARY KEY, session_id TEXT NOT NULL, time TEXT NOT NULL, action TEXT NOT NULL, outcome TEXT NOT NULL);
    ''',
}

def directory():
    path = Path(os.environ.get('MINTSTAY_DB_DIR', 'data'))
    path.mkdir(parents=True, exist_ok=True)
    return path

@contextmanager
def connect(context: str):
    if context not in CONTEXTS:
        raise ValueError(f'Unknown context: {context}')
    con = sqlite3.connect(directory() / f'{context}.sqlite3', timeout=10)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys=ON')
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

def initialize():
    for context, script in SCHEMAS.items():
        with connect(context) as con:
            con.executescript(script)
