import pandas as pd
from pathlib import Path

SRC = Path("../raw_data")
OUT = Path("../data/dblp_scholar")
A_CSV, B_CSV, GOLD_CSV = "dblp.csv", "google_scholar.csv", "matches_dblp_scholar.csv"
A_ID, B_ID = "id", "id"
GOLD_A, GOLD_B = "dblp_id", "google_scholar_id" 

OUT.mkdir(parents=True, exist_ok=True)

def load(name, id_col):
    df = pd.read_csv(SRC / name, dtype=str, keep_default_na=False).replace({"": None})
    assert df[id_col].is_unique, f"{name}: ids not unique"
    return df

a, b = load(A_CSV, A_ID), load(B_CSV, B_ID)
gold = pd.read_csv(SRC / GOLD_CSV, dtype=str)

#tecnically not needed---
if len(a) > len(b):
    a, b = b, a
    A_ID, B_ID = B_ID, A_ID
    GOLD_A, GOLD_B = GOLD_B, GOLD_A
#----------

#Sparkly wants integer ids
a_map = {k: i for i, k in enumerate(a[A_ID])}
b_map = {k: i for i, k in enumerate(b[B_ID])}
a.insert(0, "_id", a[A_ID].map(a_map).astype("int64"))
b.insert(0, "_id", b[B_ID].map(b_map).astype("int64"))
a, b = a.drop(columns=[A_ID]), b.drop(columns=[B_ID])

g = pd.DataFrame({"a_id": gold[GOLD_A].map(a_map), "b_id": gold[GOLD_B].map(b_map)})
print("gold rows with unknown ids:", g.isna().any(axis=1).sum(), "of", len(g)) #0 if we are lucky
g = g.dropna().astype("int64").drop_duplicates()

a.to_parquet(OUT / "table_a.parquet", index=False)
b.to_parquet(OUT / "table_b.parquet", index=False)
g.to_parquet(OUT / "gold.parquet", index=False)
print("rows:", len(a), len(b), len(g))