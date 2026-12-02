"""
src/capstone/clustering.py
Consumer Segmentation and Clustering Module.

Author: Omonigho Khalin Egbo (@omonigho-egbo-15)
Role: Consumer Segmentation & Clustering Analyst
Repository: jpierre-7/itds-2373-capstone
Branch: fix-clustering-issue-14
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

logger = logging.getLogger(__name__)

# Default continuous metrics (avoids raw rank, IDs, audience proxies, and 20-review cap bias)
DEFAULT_CLUSTER_FEATURES: List[str] = [
    "score",
    "popularity",
    "n_favorites",
    "episodes",
    "adjusted_review_sentiment",
]

# Right-skewed features requiring log1p transformation prior to scaling
LOG_TRANSFORM_FEATURES: List[str] = [
    "n_favorites",
    "episodes",
]

# Strategic business archetypes for streaming investment
ARCHETYPE_LABELS: Dict[str, str] = {
    "MAINSTREAM_HIT": "Mainstream Hit",
    "HIDDEN_GEM": "Hidden Gem",
    "HIGH_RATED_NICHE": "High-Rated Niche",
    "FRANCHISE_PROPERTY": "Franchise Property",
    "UNDERPERFORMER": "Underperforming Catalog",
}


@dataclass
class ClusteringPipelineResult:
    """Container holding outputs of the segmentation pipeline."""

    data: pd.DataFrame
    model: KMeans
    scaler: StandardScaler
    pca_transformer: Optional[PCA]
    silhouette: float
    inertia: float
    feature_names: List[str]
    cluster_centroids: pd.DataFrame


def add_derived_segmentation_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add log10_members and favorites_per_member when source columns exist."""
    out = df.copy()
    if "log10_members" not in out.columns and "members" in out.columns:
        out["log10_members"] = np.log10(out["members"].clip(lower=1))
    if "favorites_per_member" not in out.columns and {
        "n_favorites",
        "members",
    }.issubset(out.columns):
        denom = out["members"].replace(0, np.nan)
        out["favorites_per_member"] = (out["n_favorites"] / denom).fillna(0.0)
    return out


def preprocess_clustering_features(
    df: pd.DataFrame,
    feature_cols: Optional[List[str]] = None,
    log_cols: Optional[List[str]] = None,
    impute_missing: bool = True,
) -> Tuple[np.ndarray, StandardScaler, List[str]]:
    """Clean, transform, and standardize quantitative segmentation features."""
    prepared = add_derived_segmentation_features(df)
    features = list(feature_cols or DEFAULT_CLUSTER_FEATURES)
    log_transforms = list(log_cols if log_cols is not None else LOG_TRANSFORM_FEATURES)

    missing_cols = [c for c in features if c not in prepared.columns]
    if missing_cols:
        raise KeyError(
            f"Required feature columns missing from DataFrame: {missing_cols}"
        )

    X_df = prepared[features].astype(float).copy()

    if impute_missing:
        for col in features:
            if X_df[col].isnull().any():
                median_val = X_df[col].median()
                X_df[col] = X_df[col].fillna(median_val)
                logger.info(
                    "Imputed missing values in '%s' with median %0.4f",
                    col,
                    median_val,
                )
    else:
        X_df = X_df.dropna()

    for col in log_transforms:
        if col in X_df.columns:
            min_val = X_df[col].min()
            if pd.notna(min_val) and min_val < 0:
                X_df[col] = X_df[col] - min_val
            X_df[col] = np.log1p(X_df[col].clip(lower=0))

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_df.values)

    return X_scaled, scaler, features


def evaluate_cluster_range(
    X_scaled: np.ndarray,
    k_range: range = range(2, 11),
    random_state: int = 42,
) -> pd.DataFrame:
    """Evaluate Inertia and Silhouette scores across candidate k values."""
    records = []
    for k in k_range:
        kmeans = KMeans(
            n_clusters=k,
            init="k-means++",
            n_init=10,
            max_iter=300,
            random_state=random_state,
        )
        labels = kmeans.fit_predict(X_scaled)
        sil = silhouette_score(X_scaled, labels)
        records.append(
            {
                "k": k,
                "inertia": float(kmeans.inertia_),
                "silhouette_score": float(sil),
            }
        )

    return pd.DataFrame(records)


def summarize_clusters_original_units(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize each cluster in original units (never z-scores)."""
    if "cluster_id" not in df.columns:
        raise KeyError("Expected 'cluster_id' column in DataFrame.")

    rows: List[Dict[str, object]] = []
    for cid, grp in df.groupby("cluster_id", sort=True):
        row: Dict[str, object] = {
            "cluster_id": cid,
            "cluster_label": (
                grp["cluster_label"].iloc[0]
                if "cluster_label" in grp.columns
                else f"Cluster {cid}"
            ),
            "n_titles": int(len(grp)),
        }
        if "score" in grp.columns:
            row["median_score"] = round(float(grp["score"].median()), 2)
            row["share_score_ge_8"] = round(float((grp["score"] >= 8).mean()), 4)
        if "members" in grp.columns:
            row["median_members"] = round(float(grp["members"].median()), 1)
        if "episodes" in grp.columns:
            row["median_episodes"] = round(float(grp["episodes"].median()), 1)
        if "adjusted_review_sentiment" in grp.columns:
            row["sentiment_non_null_share"] = round(
                float(grp["adjusted_review_sentiment"].notna().mean()), 4
            )
        if {"franchise_size", "is_sequel"}.issubset(grp.columns):
            orig = grp[~grp["is_sequel"].astype(bool)]
            row["orig_franchise_growth"] = (
                round(float((orig["franchise_size"] > 1).mean()), 4)
                if len(orig) > 0
                else np.nan
            )
        if {"title", "members"}.issubset(grp.columns):
            row["top_titles_by_members"] = (
                grp.sort_values("members", ascending=False)["title"]
                .head(3)
                .tolist()
            )
        rows.append(row)

    return pd.DataFrame(rows)


def assign_strategic_archetypes(
    centroids_df: pd.DataFrame,
) -> Dict[int, str]:
    """Map unsupervised cluster indices to strategic streaming business archetypes."""
    cluster_ids = list(centroids_df.index)
    assigned: Dict[int, str] = {}
    available_ids = set(cluster_ids)

    # 1. Underperformer: lowest score centroid
    if "score" in centroids_df.columns and available_ids:
        underperformer_id = centroids_df.loc[list(available_ids), "score"].idxmin()
        assigned[underperformer_id] = ARCHETYPE_LABELS["UNDERPERFORMER"]
        available_ids.remove(underperformer_id)

    # 2. Franchise Property: highest episode count among remaining
    if "episodes" in centroids_df.columns and len(available_ids) > 1:
        franchise_id = centroids_df.loc[list(available_ids), "episodes"].idxmax()
        assigned[franchise_id] = ARCHETYPE_LABELS["FRANCHISE_PROPERTY"]
        available_ids.remove(franchise_id)

    # 3. Mainstream Hit: highest n_favorites (or log10_members) among remaining
    pop_metric = next(
        (
            c
            for c in ["n_favorites", "log10_members", "popularity"]
            if c in centroids_df.columns
        ),
        None,
    )
    if pop_metric and len(available_ids) > 1:
        mainstream_id = centroids_df.loc[list(available_ids), pop_metric].idxmax()
        assigned[mainstream_id] = ARCHETYPE_LABELS["MAINSTREAM_HIT"]
        available_ids.remove(mainstream_id)

    # 4. Hidden Gem: highest sentiment/score among remaining
    if len(available_ids) > 1:
        sent_metric = (
            "adjusted_review_sentiment"
            if "adjusted_review_sentiment" in centroids_df.columns
            else "score"
        )
        hidden_gem_id = centroids_df.loc[list(available_ids), sent_metric].idxmax()
        assigned[hidden_gem_id] = ARCHETYPE_LABELS["HIDDEN_GEM"]
        available_ids.remove(hidden_gem_id)

    # 5. Remaining clusters: High-Rated Niche or descriptive fallback
    for remaining_id in available_ids:
        assigned[remaining_id] = ARCHETYPE_LABELS["HIGH_RATED_NICHE"]

    return assigned


def run_clustering_pipeline(
    df: pd.DataFrame,
    n_clusters: int = 5,
    feature_cols: Optional[List[str]] = None,
    log_cols: Optional[List[str]] = None,
    random_state: int = 42,
    compute_pca: bool = True,
) -> ClusteringPipelineResult:
    """Execute end-to-end segmentation: preprocess, fit K-Means, label archetypes, and project 2D PCA."""
    result_df = add_derived_segmentation_features(df)

    X_scaled, scaler, features = preprocess_clustering_features(
        result_df, feature_cols=feature_cols, log_cols=log_cols
    )

    kmeans = KMeans(
        n_clusters=n_clusters,
        init="k-means++",
        n_init=10,
        max_iter=300,
        random_state=random_state,
    )
    labels = kmeans.fit_predict(X_scaled)
    result_df["cluster_id"] = labels

    inertia = float(kmeans.inertia_)
    sil = float(silhouette_score(X_scaled, labels))

    centroids_unscaled = pd.DataFrame(
        scaler.inverse_transform(kmeans.cluster_centers_),
        columns=features,
        index=range(n_clusters),
    )
    archetype_map = assign_strategic_archetypes(centroids_unscaled)
    result_df["cluster_label"] = result_df["cluster_id"].map(archetype_map)

    pca_transformer = None
    if compute_pca:
        pca_transformer = PCA(n_components=2, random_state=random_state)
        pca_coords = pca_transformer.fit_transform(X_scaled)
        result_df["pca_x"] = pca_coords[:, 0]
        result_df["pca_y"] = pca_coords[:, 1]

    return ClusteringPipelineResult(
        data=result_df,
        model=kmeans,
        scaler=scaler,
        pca_transformer=pca_transformer,
        silhouette=sil,
        inertia=inertia,
        feature_names=features,
        cluster_centroids=centroids_unscaled,
    )
