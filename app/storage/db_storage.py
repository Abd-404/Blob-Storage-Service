import sqlite3
from app.storage.storage_backend import StorageBackend
from app.database import DB_FILE

class DBStorageBackend(StorageBackend):
    def __init__(self, db_file=DB_FILE):
        self.db_file = db_file
        conn = sqlite3.connect(self.db_file)
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS blob_data (
                id TEXT PRIMARY KEY,
                data BLOB
            )
        """)
        conn.commit()
        conn.close()

    def save(self, blob_id: str, data: bytes):
        conn = sqlite3.connect(self.db_file)
        c = conn.cursor()
        c.execute("INSERT INTO blob_data (id, data) VALUES (?, ?)", (blob_id, data))
        conn.commit()
        conn.close()

    def retrieve(self, blob_id: str) -> bytes:
        conn = sqlite3.connect(self.db_file)
        c = conn.cursor()
        c.execute("SELECT data FROM blob_data WHERE id = ?", (blob_id,))
        row = c.fetchone()
        conn.close()
        if not row:
            raise FileNotFoundError(f"Blob '{blob_id}' not found in DB")
        return row[0]
