import math

import pandas as pd
import pytest

from capstone.eda import genre_columns, genre_summary, grew_into_franchise


def table(*rows):
    """A small anime table from (franchise_size, is_sequel, genre_action, genre_drama, score, members, sentiment) rows."""
    cols = ["franchise_size", "is_sequel", "genre_action", "genre_drama", "score", "members", "adjusted_review_sentiment"]
    return pd.DataFrame([dict(zip(cols, r)) for r in rows]).assign(genre_count=lambda d: d["genre_action"] + d["genre_drama"])


def test_genre_columns_are_the_flags_without_genre_count():
    assert genre_columns(table((1, False, True, False, 7.0, 100, 0.2))) == ["genre_action", "genre_drama"]


def test_grew_into_franchise_flags_originals_and_skips_sequels():
    anime = table(
        (3, False, True, False, 8.0, 900, 0.2),   # original with later entries
        (1, False, True, False, 6.0, 100, 0.1),   # standalone original
        (3, True, True, False, 7.5, 500, 0.2),    # sequel
    )
    grew = grew_into_franchise(anime)

    assert grew[:2].tolist() == [True, False]
    assert pd.isna(grew[2])  # sequels never count as originals
    assert grew.mean() == 0.5  # 1 of 2 originals grew


def test_genre_summary_rates_and_medians():
    anime = table(
        (2, False, True, False, 8.0, 1000, 0.3),
        (1, False, True, True, 6.0, 100, math.nan),   # no reviews: sentiment skipped
        (2, True, True, False, 7.0, 400, 0.1),        # sequel: in counts and medians, not in franchise_rate
        (1, False, False, True, math.nan, 50, 0.0),   # no score: score median skips it
    )
    summary = genre_summary(anime)

    action = summary.loc["action"]
    assert action["titles"] == 3 and action["originals"] == 2
    assert action["franchise_rate"] == pytest.approx(0.5)
    assert action["median_score"] == pytest.approx(7.0)
    assert action["median_members"] == pytest.approx(400)
    assert action["median_sentiment"] == pytest.approx(0.2)

    drama = summary.loc["drama"]
    assert drama["median_score"] == pytest.approx(6.0)
    assert drama["franchise_rate"] == 0
    assert summary.index.tolist() == ["action", "drama"]  # most titles first
