# db/init_db.py
import sqlite3
import os

# Ensure data directory exists
os.makedirs("data", exist_ok=True)

# Connect to (or create) the database
db_path = "data/papers.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Define schema
schema = """
CREATE TABLE IF NOT EXISTS papers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pmid TEXT UNIQUE,
    title TEXT,
    abstract TEXT,
    pub_date TEXT,
    journal TEXT,
    source TEXT
);
"""

# Execute schema
cursor.executescript(schema)
conn.commit()
conn.close()

print(f"Database initialized successfully at {db_path}")
