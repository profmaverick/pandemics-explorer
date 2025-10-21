import sqlite3

conn = sqlite3.connect("data/papers.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS entities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id INTEGER,
    entity TEXT,
    entity_type TEXT,
    FOREIGN KEY(paper_id) REFERENCES papers(id)
);
""")

conn.commit()
conn.close()
print("Entities table created successfully.")
