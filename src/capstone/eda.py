"""Shared EDA definitions (#7), reused by the dashboard (#8) and the franchise picks (#11, #13, #14).

Owner: Leonardo (Market Intelligence & Visualization Analyst).

Keeping these in one place means every notebook that asks "which genres franchise most?" or
"did this original grow into a franchise?" gets the same answer.
"""

import pandas as pd


def genre_columns(anime: pd.DataFrame) -> list[str]:
    """The genre_* flag columns (one True/False column per genre), without the genre_count number."""
    return [c for c in anime.columns if c.startswith("genre_") and c != "genre_count"]


def grew_into_franchise(anime: pd.DataFrame) -> pd.Series:
    """For each original (is_sequel False): True if its franchise has more than one entry, else False.

    Sequels get <NA>: they are part of a franchise by definition, so counting them would inflate the rate.
    The mean of the result is the share of originals that grew into a franchise.
    Note: franchise and franchise_size come from a title-matching rule (#5), so a few franchises are split or merged.
    """
    grew = (anime["franchise_size"] > 1).astype("boolean")
    return grew.mask(anime["is_sequel"].astype(bool))


def genre_summary(anime: pd.DataFrame) -> pd.DataFrame:
    """One row per genre: how many titles, their typical rating, audience, franchise rate and review sentiment.

    Medians, not means, because members and scores are skewed. Blank values (no score, no reviews) are skipped.
    franchise_rate is the share of the genre's originals that grew into a franchise (see grew_into_franchise).
    """
    grew = grew_into_franchise(anime)
    rows = []
    for col in genre_columns(anime):
        titles = anime[anime[col].astype(bool)]
        rows.append({
            "genre": col.removeprefix("genre_"),
            "titles": len(titles),
            "originals": int(grew[titles.index].notna().sum()),
            "median_score": titles["score"].median(),
            "median_members": titles["members"].median(),
            "franchise_rate": grew[titles.index].mean(),
            "median_sentiment": titles["adjusted_review_sentiment"].median(),
        })
    return pd.DataFrame(rows).set_index("genre").sort_values("titles", ascending=False)
