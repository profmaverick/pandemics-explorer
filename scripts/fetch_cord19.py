import os
import requests
import pandas as pd

OUTDIR = "data"
os.makedirs(OUTDIR, exist_ok=True)

# pick a stable release date from the historical list, e.g. 2022-06-02
# change the date if you want a different snapshot
url = "https://ai2-semanticscholar-cord-19.s3-us-west-2.amazonaws.com/2022-06-02/metadata.csv"
out_path = os.path.join(OUTDIR, "metadata.csv")

print("Downloading metadata.csv ...")
with requests.get(url, stream=True) as r:
    r.raise_for_status()
    with open(out_path, "wb") as f:
        for chunk in r.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
print("Saved to", out_path)

# load with pandas and sample 1000 rows with abstracts
df = pd.read_csv(out_path)
print("Total rows in metadata:", len(df))

# keep only rows that have an abstract and non-empty publish_time if you want
df_abstract = df[df['abstract'].notna()].copy()
print("Rows with abstract:", len(df_abstract))

sample_n = min(1000, len(df_abstract))
sample = df_abstract.sample(n=sample_n, random_state=42)
sample.to_csv(os.path.join(OUTDIR, "sample_1000.csv"), index=False)
print("Saved sample_1000.csv with", sample_n, "rows")
