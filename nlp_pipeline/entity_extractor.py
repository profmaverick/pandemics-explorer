# nlp_pipeline/entity_extractor.py
import os
import spacy
import pandas as pd
import sqlite3
from tqdm import tqdm
import matplotlib.pyplot as plt

# Load SciSpacy model
print("Loading model... (this may take a few seconds)")
nlp = spacy.load("en_core_sci_sm")
print("Model loaded")

def extract_entities(text):
    """Extract biomedical entities using SciSpacy."""
    doc = nlp(text)
    entities = []
    for ent in doc.ents:
        entities.append((ent.text.strip(), ent.label_))
    return entities

def load_lookup_tables():
    """Load MeSH and DrugBank lookup tables into dictionaries."""
    mesh_path = os.path.join(os.path.dirname(__file__), "lookups/mesh_lookup.csv")
    drug_path = os.path.join(os.path.dirname(__file__), "lookups/drugbank_lookup.csv")

    mesh_dict = {}
    drug_dict = {}

    if os.path.exists(mesh_path):
        mesh_df = pd.read_csv(mesh_path)
        mesh_dict = dict(zip(mesh_df['entity'].str.lower(), mesh_df['normalized']))

    if os.path.exists(drug_path):
        drug_df = pd.read_csv(drug_path)
        drug_dict = dict(zip(drug_df['entity'].str.lower(), drug_df['normalized']))

    return mesh_dict, drug_dict

def normalize_entity(entity_text, entity_type, mesh_dict, drug_dict):
    """Normalize an entity text using lookup tables."""
    if not entity_text:
        return entity_text
    key = entity_text.lower().strip()

    if entity_type in ("DISEASE", "DISORDER", "SYMPTOM"):
        return mesh_dict.get(key, entity_text)
    elif entity_type in ("CHEMICAL", "DRUG", "PHARMACOLOGIC_SUBSTANCE"):
        return drug_dict.get(key, entity_text)
    else:
        # if entity type not covered, return original
        return entity_text

def process_abstracts(db_path="data/papers.db", limit=200):
    """Fetch abstracts from DB, extract and normalize entities, then store them."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT id, abstract FROM papers WHERE abstract IS NOT NULL LIMIT ?", (limit,))
    rows = cursor.fetchall()

    mesh_dict, drug_dict = load_lookup_tables()

    all_entities = []
    for paper_id, abstract in tqdm(rows, desc="Extracting & normalizing entities"):
        if not abstract:
            continue
        ents = extract_entities(abstract)
        for ent_text, ent_type in ents:
            normalized = normalize_entity(ent_text, ent_type, mesh_dict, drug_dict)
            all_entities.append((paper_id, ent_text, ent_type, normalized))

    cursor.executemany(
        "INSERT INTO entities (paper_id, entity, entity_type, normalized_entity) VALUES (?, ?, ?, ?)", 
        all_entities
    )
    conn.commit()
    conn.close()

    print(f"Extracted and normalized {len(all_entities)} entities.")
    return all_entities

def visualize_top_entities(db_path="data/papers.db", entity_type_filter=None, top_n=10):
    """Plot top N frequent normalized entities of a given type."""
    conn = sqlite3.connect(db_path)
    query = "SELECT normalized_entity FROM entities WHERE normalized_entity IS NOT NULL"
    params = ()

    if entity_type_filter:
        query += " AND entity_type = ?"
        params = (entity_type_filter,)

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()

    if df.empty:
        print("No entities found.")
        return

    top_entities = df['normalized_entity'].value_counts().head(top_n)
    top_entities.plot(kind="barh", title=f"Top {top_n} Normalized {entity_type_filter or 'Entities'}")
    plt.xlabel("Frequency")
    plt.ylabel("Entity")
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    # Extract entities from DB
    process_abstracts(limit=300)

    # Visualize top entities (all types)
    visualize_top_entities()

    # Optional: visualize only drugs or diseases
    # visualize_top_entities(entity_type_filter="CHEMICAL")
    # visualize_top_entities(entity_type_filter="DISEASE")
