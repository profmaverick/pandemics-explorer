# scripts/fetch_pubmed.py

from Bio import Entrez
import pandas as pd
import time
import os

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
            except Exception:
                abstract = None
                title = None
            abstracts.append({
                "pmid": str(pmid),
                "title": title,
                "abstract": abstract
            })
        # Rate limiting
        time.sleep(0.34)  # ~3 req/sec if no API key
    return abstracts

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
