"""Print the evidence table for the Top-10 slide (capstone presentation, Dec 7).

Run from the repo root on main:  uv run python presentation/top10_evidence_table.py
Prints rating, audience, loyalty, review sentiment, review count, cluster and
franchise size for the 10 titles in Aaliyah's ranking (notebook cell 21), so the
slide uses numbers printed by code. The model probability and acquisition score
are not recomputed here; take them from the notebook's printed table.
"""

import pandas as pd

from capstone.clustering import run_clustering_pipeline
from capstone.dataset import load_anime

TOP10 = [
    "Fullmetal Alchemist: Brotherhood",
    "Gintama",
    "Kimi no Na wa.",
    "Steins;Gate",
    "Sen to Chihiro no Kamikakushi",
    "Monogatari Series: Second Season",
    "Clannad: After Story",
    "Cowboy Bebop",
    "Haikyuu!!",
    "Great Teacher Onizuka",
]

df = load_anime()
clustered = run_clustering_pipeline(df, n_clusters=5, random_state=42).data
df["cluster_label"] = clustered["cluster_label"]
df["fav_per_1k"] = df["n_favorites"] / df["members"] * 1000

cols = [
    "title", "score", "members", "popularity_index", "n_favorites", "fav_per_1k",
    "adjusted_review_sentiment", "n_reviews", "episodes", "start_year",
    "cluster_label", "franchise", "franchise_size", "is_sequel",
]
picks = df[df["title"].isin(TOP10)][cols].copy()
picks["order"] = picks["title"].map({t: i for i, t in enumerate(TOP10, 1)})
picks = picks.sort_values("order").drop(columns="order")

missing = set(TOP10) - set(picks["title"])
if missing:
    print("NOT FOUND (check exact title):", sorted(missing))

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", None)
print(picks.round({"fav_per_1k": 2, "adjusted_review_sentiment": 3, "popularity_index": 1}).to_string(index=False))
print("\nCatalog medians for comparison: score", round(df["score"].median(), 2),
      "| members", int(df["members"].median()))
