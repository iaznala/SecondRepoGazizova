"""Small repository helpers; each context owns its own SQLite database."""
from datetime import datetime, timezone
from uuid import uuid4
from app.db import connect

def uid():
    return str(uuid4())

def now():
    return datetime.now(timezone.utc).isoformat()

def one(context, sql, args=()):
    with connect(context) as c:
        row = c.execute(sql, args).fetchone()
        return dict(row) if row else None

def many(context, sql, args=()):
    with connect(context) as c:
        return [dict(r) for r in c.execute(sql, args).fetchall()]

def execute(context, sql, args=()):
    with connect(context) as c:
        return c.execute(sql, args).rowcount
