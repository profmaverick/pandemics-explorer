# dashboard/app.py
import os
from fastapi import FastAPI, Query
from sqlalchemy import create_engine, text

app = FastAPI()
db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../db/papers.db"))
engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})

@app.get("/search")
def search(q: str = Query(..., min_length=1), limit: int = 20):
    with engine.connect() as conn:
        sql = text("SELECT cord_uid, title, abstract, publish_time FROM papers WHERE title LIKE :q OR abstract LIKE :q LIMIT :limit")
        rows = conn.execute(sql, {"q": f"%{q}%", "limit": limit}).mappings().all()
    return rows
