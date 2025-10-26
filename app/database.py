import sqlite3
from datetime import datetime, timezone
from app.storage.storage_type import StorageType

DB_FILE = "metadata.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS blobs (
            id TEXT PRIMARY KEY,
            size INTEGER,
            created_at TEXT,
            storage_type TEXT
        )
    """)
    conn.commit()
    conn.close()


def insert_blob_metadata(blob_id, size, storage_type: StorageType):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO blobs (id, size, created_at, storage_type) VALUES (?, ?, ?, ?)",
              (blob_id, size, datetime.now(timezone.utc).isoformat(), storage_type.value))
    conn.commit()
    conn.close()


def blob_exists(blob_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id FROM blobs WHERE id = ?", (blob_id,))
    exists = c.fetchone() is not None
    conn.close()
    return exists


def get_blob_metadata(blob_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT size, created_at, storage_type FROM blobs WHERE id = ?", (blob_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return {"size": row[0], "created_at": row[1], "storage_type": StorageType(row[2])}
    return None
