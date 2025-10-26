import sqlite3

DB_FILE = "metadata.db"

conn = sqlite3.connect(DB_FILE)
c = conn.cursor()

print("---- blobs table ----")
c.execute("SELECT * FROM blobs")
for row in c.fetchall():
    print(row)

print("\n---- blob_data table ----")
c.execute("SELECT id, data FROM blob_data")
for row in c.fetchall():
    print(row)

conn.close()
