from Bio import Entrez
import pandas as pd
import time
import os
import sqlite3

# Always identify yourself to NCBI!
Entrez.email = "shaunninan2@gmail.com"  # replace with your real email
Entrez.api_key = os.getenv("NCBI_API_KEY")  # put your key in .env for safety

def search_pubmed(query: str, retmax: int = 200):
    """Search PubMed with a query and return a list of PMIDs."""
    handle = Entrez.esearch(db="pubmed", term=query, retmax=retmax)
    record = Entrez.read(handle)
    return record["IdList"]

def fetch_abstracts(pmids: list):
    """Fetch abstracts for a list of PMIDs, in batches of 200."""
    abstracts = []
    for i in range(0, len(pmids), 200):
        batch = pmids[i:i+200]
        handle = Entrez.efetch(db="pubmed", id=",".join(batch), retmode="xml")
        records = Entrez.read(handle)
        for r in records['PubmedArticle']:
            try:
                pmid = r['MedlineCitation']['PMID']
                title = r['MedlineCitation']['Article']['ArticleTitle']
                abstract = r['MedlineCitation']['Article']['Abstract']['AbstractText'][0]
                journal = r['MedlineCitation']['Article']['Journal']['Title']
                pub_date = r['MedlineCitation']['Article']['Journal']['JournalIssue']['PubDate']

            except Exception:
                abstract = None
                title = None
                journal = None
                pub_date = None
            abstracts.append({
                "pmid": str(pmid),
                "title": title,
                "abstract": abstract,
                "journal": journal,
                "pub_date": pub_date
            })
        # Rate limiting
        time.sleep(0.34)  # ~3 req/sec if no API key
    return abstracts

def _format_pub_date(pub_date):
    """Normalize pub_date (dict/DictionaryElement) into a simple string or None."""
    if pub_date is None:
        return None
    try:
        # dict-like (e.g. {'Year': '2025', 'Month': 'Oct', 'Day': '19'})
        if isinstance(pub_date, dict):
            y = pub_date.get("Year") or pub_date.get("year")
            m = pub_date.get("Month") or pub_date.get("month")
            d = pub_date.get("Day") or pub_date.get("day")
            parts = [p for p in (y, m, d) if p]
            return "-".join(parts) if parts else None
        # fallback: convert any other object (including Entrez DictionaryElement) to string
        return str(pub_date)
    except Exception:
        return str(pub_date)

def save_to_sqlite(records, db_path="data/papers.db"):
    """Insert fetched PubMed records into SQLite DB."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    for rec in records:
        pub_date = _format_pub_date(rec.get("pub_date"))
        cursor.execute("""
            INSERT OR IGNORE INTO papers (pmid, title, abstract, pub_date, journal, source)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            rec.get("pmid"),
            rec.get("title"),
            rec.get("abstract"),
            pub_date,
            rec.get("journal"),
            "pubmed"
        ))

    conn.commit()
    conn.close()
    print(f"Saved {len(records)} records into database.")

if __name__ == "__main__":
    query = "pandemic OR pandemics OR SARS-CoV-2[Title/Abstract]"
    ids = search_pubmed(query, retmax=500)
    print("Found", len(ids), "PubMed IDs")

    abslist = fetch_abstracts(ids[:200])  # fetch first 200 to start
    print("Fetched:", len(abslist))

    # Save to CSV for use in pipeline
    os.makedirs("data", exist_ok=True)
    out_path = "data/pubmed_sample.csv"
    pd.DataFrame(abslist).to_csv(out_path, index=False)
    print("Saved abstracts to", out_path)

    # save into SQLite
    save_to_sqlite(abslist)
