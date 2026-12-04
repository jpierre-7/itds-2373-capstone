# Exploratory Data Analysis

_Author: Leonardo (Market Intelligence & Visualization Analyst), ticket #7. Figures come from `notebooks/leonardo/02-eda.ipynb` (chart numbers below refer to it; every number is printed in its "Headline numbers" or descriptive statistics cells). Shared definitions are in `src/capstone/eda.py`, covered by automated tests in `tests/test_eda.py`. Column definitions are in `docs/data-dictionary.md`._

## Overview

The brief asks which characteristics make anime successful, and where to look for 10 titles that **draw large audiences**, have **strong review sentiment**, can **grow into franchises** and look **underpriced**. We explored the cleaned catalog of **16,216 anime** with 16 charts, following the evidence one question at a time: the market's shape, then each required relationship (rating ↔ popularity, genre ↔ audience scores, episode count ↔ ratings, popularity ↔ review volume, review sentiment ↔ ratings), then franchise growth, market trends and how the metrics connect.

**Conventions.** Correlations are **Spearman**, which compares rankings so a few giant titles can't dominate. Typical values are **medians**, because audience sizes are extremely skewed.

**Headline result.** Quality is the thread that ties the goals together. Better-rated anime reach bigger audiences (Spearman 0.68), earn far more loyal fans, and are much more likely to grow into franchises: **47%** of originals rated 8+ did, against **7%** of those rated under 6. These franchise rates will be re-checked after the franchise rule fix in #28.

## 1. The data at a glance

**Coverage.** Rating, episodes and start year exist for 97–98% of titles. Review evidence (review scores, sentiment) exists for only **50%**, and only **14%** have 10+ reviews, where an average is stable. Only 29% have any favorites, because favorites come from the profiles of users who wrote reviews.

| Feature | Mean | Median | Min | Max | Skew |
|---|---|---|---|---|---|
| `score` (rating, 1–10) | 6.35 | 6.37 | 1.25 | 9.23 | −0.24 |
| `members` (list adds) | 27,592 | 1,840 | 25 | 1,871,043 | 7.61 |
| `episodes` | 11.7 | 2 | 1 | 3,057 | 31.3 |
| `n_reviews` | 8.1 | 1 | 0 | 1,292 | 12.7 |
| `n_favorites` | 13.3 | 0 | 0 | 4,914 | 21.3 |
| `adjusted_review_score` | 7.14 | 7.24 | 2.49 | 9.34 | −0.82 |
| `adjusted_review_sentiment` | 0.19 | 0.19 | −0.08 | 0.43 | −0.22 |
| `franchise_size` | 3.47 | 1 | 1 | 67 | 5.66 |

Ratings, review scores and sentiment are balanced (mean ≈ median). Audience-type measures are extremely right-skewed. For `members`, the mean is about **15×** the median and only 17% of titles are above the mean: 42% of titles have under 1,000 members, while 25 titles have over a million (the largest is *Death Note*). The analysis therefore uses medians and log scales throughout.

## 2. Findings

### 2.1 The market is a long tail (charts 1–3)

- The median rating is **6.37**, and only **3%** of rated titles reach 8.1+. An 8+ title is a rare asset.
- The top 1% of titles hold **27%** of all members and the top 10% hold **79%**.
- Comedy (5,640 titles), action, fantasy, adventure and sci-fi crowd the catalog.

### 2.2 Quality draws crowds: rating ↔ popularity (chart 4)

- Rating and audience size move together (**Spearman 0.68**), the strongest single relationship in the catalog.
- The classic "hidden gem" corner (high rating, small audience) is unreliable: its 43 titles rated 8+ have a median of just 113 members, so their ratings rest on a handful of voters.
- A more credible **underpriced zone** is titles rated 8+ with an audience between the median and the top 10% (1,818–63,298 members): **146** titles, **47** of them originals. They are loved and proven with real viewers, but not yet blockbusters.

### 2.3 Where to dig: genre ↔ audience scores (charts 5–6)

Among genres with 300+ originals:

| Goal | Leading genres | Weakest genres |
|---|---|---|
| Rating (median) | mystery 7.24, shounen 7.08, seinen 7.00 | dementia 4.99, music 5.57, kids 6.03 |
| Audience (median members) | ecchi 21,238, romance 17,307, supernatural 16,890, school 16,336 | kids 169, music 251 |
| Franchise rate (originals) | ecchi 34%, school 32%, shounen and super power 31%, supernatural 30% | dementia 2%, music and hentai 6%, kids 9% |

**Shounen, supernatural, romance, school and seinen** are strong on all three goals at once. Median review sentiment barely varies by genre (0.15–0.23) and follows tone rather than quality (section 2.6).

### 2.4 The right format: episode count ↔ ratings (chart 7)

One or two seasons (**13–26 episodes**) is the sweet spot: median rating 6.81 and median audience 9,154, the highest of any format. Single episodes (films, specials and OVAs, which the data can't separate) have the lowest typical rating (6.13) and audience (705). The overall link is weak (Spearman 0.27), so longer is not simply better.

### 2.5 Loud vs. loyal: popularity ↔ review volume (charts 8–9)

- Review volume tracks audience size (**Spearman 0.80**), but the counts have scrape artifacts: **172** titles have exactly 20 reviews (a page limit), and some huge titles have none, such as *Hunter x Hunter (2011)* with over a million members. `members` is the better audience measure.
- **Loyalty** (favorites per member) rises with rating (Spearman 0.50, titles with 10,000+ members). The median is 0.12 favorites per 1,000 members for titles rated 7–8 and **0.48** for titles rated 8+, about 4× higher. Devoted fans are the audience that buys merchandise and follows spin-offs.

### 2.6 What fans say: review sentiment ↔ ratings (charts 10–12)

- Sentiment agrees with review scores (**Spearman 0.61**, titles with 10+ reviews) and less with the all-user rating (0.40), because reviewers are a small, opinionated subset.
- **Sentiment depends on genre tone.** Across genres, a genre's review score and the sentiment of its 9–10 reviews are unrelated (Spearman 0.00): thriller and psychological titles earn top scores with dark vocabulary. Sentiment is a fair comparison only **within a genre** (see `report/sentiment-analysis.md`).
- **What fans value:** a reviewer's overall score follows enjoyment (0.90), story (0.87) and characters (0.86) much more than sound (0.70) or animation (0.65). Characters are also what spin-offs and merchandise sell.

### 2.7 The franchise trail (charts 13–14)

An **original** is a first entry (`is_sequel` False). It "grew into a franchise" when its franchise has more entries (`grew_into_franchise()` in `src/capstone/eda.py`). Comparing sequels with originals would be misleading, because only successful shows get sequels (survivorship), so this analysis looks at originals only.

| Rating of the original | under 6 | 6–7 | 7–8 | 8+ |
|---|---|---|---|---|
| Share that grew into a franchise | 7% | 17% | 32% | **47%** |

Overall, **17%** of 11,922 originals grew. Those that grew had far bigger audiences (median **14,379** vs **826** members), higher ratings (6.81 vs 6.10) and more loyal fans. A **high rating plus a large, loyal audience** is the profile of a future franchise.

### 2.8 Market trends (chart 15)

- **Output** rose to about 691 titles a year in 2010–14 (2015–21 shows 596, but 2020–21 are incomplete in this snapshot).
- **Ratings** rose until the 2000s (median 6.07 before 1990 → 6.49) and have been flat since.
- **Audiences** peaked for 2010–14 titles (median 4,098 members). 2015–21 titles are lower (3,009) partly because they've had less time to collect members, and their franchise share is lower (16% vs 21%) because many sequels haven't been made yet. Recent strong titles are therefore **undervalued** by both measures.

### 2.9 How the metrics connect (chart 16)

- `members` and `popularity_index` carry the same information (Spearman 1.00). `franchise_members` (0.91), `n_reviews` (0.80) and `n_favorites` (0.70) largely repeat audience size.
- Review quality is a **separate dimension**: `adjusted_review_score` and `adjusted_review_sentiment` agree with each other (0.57) but barely relate to audience size (0.18 and 0.14).
- `genre_count` correlates with rating (0.46) and audience (0.49), probably because well-known titles get more genre tags.

## 3. Where the evidence points

Combining the findings, a strong licensing lead is an **original rated 8+** with an audience at least as large as a typical franchise original (14,379 members). **292** originals qualify:

- **157 proven IP**, already franchises, led by *Steins;Gate*, *Kimetsu no Yaiba*, *Made in Abyss* and *Cowboy Bebop*. Safer, but probably more expensive. Because of the franchise rule (#28), *Gintama°*, *Gintama'* and *Gintama.* appear as three separate originals in this list, although they are one franchise.
- **86 untapped series**, still standalone, such as *Vinland Saga*, *Great Teacher Onizuka*, *Monster*, *Samurai Champloo* and *Boku dake ga Inai Machi*. These match the profile of past franchise successes before they grew.
- **49 untapped films or single episodes**, such as *Kimi no Na wa.* and *Sen to Chihiro no Kamikakushi*. Huge and well loved, but a film is usually a complete story, so its franchise value is more about re-releases and merchandise than sequels.

This is a shortlist, not the Top 10. The final ranking combines it with the clusters and the predictive model.

## 4. Implications for clustering and modeling

- **Clustering:** use one column per idea (log `members` *or* `popularity_index`, not both), add one review-quality column, and use loyalty (`n_favorites / members`) rather than raw favorites. Review-based columns exist for only half the titles, so filling the other half with the median creates an artificial group.
- **Modeling:** "an original grows into a franchise" is an on-brief target whose rate climbs clearly with rating, so it is learnable. Columns built from a target must be excluded (leakage): `franchise_size`, `franchise_members` and `is_sequel` for a franchise target; `ranked` (MyAnimeList's rank by score) for a rating target; `popularity` and `popularity_index` for an audience target. Classes are imbalanced (17% of originals grew; 3% of rated titles score 8.1+), so precision, recall and F1 matter more than accuracy.

## 5. Limitations

- **Half the catalog has no reviews**, so review scores and sentiment describe the reviewed half only.
- **Small audiences give noisy ratings.** Titles with a few hundred members can show extreme scores.
- **The franchise rule is a title match** (#5). It splits some franchises (the Gintama entries land in 5 groups) and misses some Japanese sequel words (*Zoku*, *San*, *Shi*), so several leads in both lists are actually sequels or duplicates and must be checked by hand. The fix is tracked in #28.
- **The snapshot is around 2020**, so recent titles have had less time to gather members and sequels.
- **No format column**: films, specials and OVAs are mixed together as single episodes.
- These are associations, not causes. A high rating goes with franchise growth, but the data can't show that the rating caused it.

## 6. Executive Dashboard and Business Implications

_Ticket #8 — Market Intelligence & Visualization_

The exploratory data analysis was consolidated
into an executive dashboard containing 12 key
visualizations with supporting business insights.

### Key Success Factors

- High audience ratings and strong popularity.
- High-performing genres.
- Seasonal formats containing 13–26 episodes.
- Strong audience engagement and fan loyalty.
- Positive review sentiment, interpreted within genre.
- Long-term franchise growth potential.

### Business Application

The streaming service should balance established
hits with highly rated titles that demonstrate
potential for audience growth.

The analysis identifies 146 potential acquisition
opportunities within the underpriced zone.
Actual licensing costs must be evaluated before
determining their financial value.

Franchise classifications require additional
validation as identified in Ticket #28.

### Supporting Deliverables

- `notebooks/Yiesha/03-eda-dashboard.ipynb`
- `report/business-insights.md`
- `report/market-trends.md`

These deliverables translate the exploratory
findings from Ticket #7 into actionable business
recommendations for content acquisition and
franchise investment.
