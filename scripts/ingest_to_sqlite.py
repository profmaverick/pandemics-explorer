import os, pandas as pd
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker

os.makedirs("db", exist_ok=True)
DB_URL = "sqlite:///db/papers.db"
engine = create_engine(DB_URL, echo=False, future=True)
Base = declarative_base()

class Paper(Base):
    __tablename__ = "papers"
    id = Column(Integer, primary_key=True)
    cord_uid = Column(String, unique=True, nullable=False)
    title = Column(Text)
    abstract = Column(Text)
    publish_time = Column(String)
    doi = Column(String)
    journal = Column(String)

Base.metadata.create_all(engine)
Session = sessionmaker(engine)
session = Session()

df = pd.read_csv("data/sample_1000.csv")
for _, r in df.iterrows():
    p = Paper(
        cord_uid = str(r.get("cord_uid")),
        title = r.get("title"),
        abstract = r.get("abstract"),
        publish_time = r.get("publish_time"),
        doi = r.get("doi"),
        journal = r.get("journal"))
    session.merge(p)  # merge avoids duplicates if re-runs
session.commit()
print("Ingested rows:", session.query(Paper).count())
