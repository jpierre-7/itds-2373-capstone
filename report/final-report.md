# Final Report: Anime Acquisition Strategy

*ITDS 2373 Data Mining Methods capstone. Team: John Pierre, Leonardo Chica, Yiesha, Omonigho Egbo, Aaliyah. Assembled by John (close-out, Dec 8, 2026) from each member's reports and notebooks. Every number comes from code saved on `main`; each section names the notebook that printed it.*

**Reproduce:** `uv sync && uv run build-dataset`, then run the notebooks under `notebooks/`. The data is the Kaggle [Anime Dataset with Reviews – MyAnimeList](https://www.kaggle.com/datasets/marlesson/myanimelist-dataset-animes-profiles-reviews) (snapshot about 2020).

## Executive summary

A streaming service asked which **10 anime** to license so that they draw large audiences, have strong review sentiment and can grow into franchises. We cleaned the MyAnimeList catalog (16,216 anime, 130,517 reviews), explored it with 16 charts, clustered it into five investment groups, trained classifiers that predict a high rating, and combined the model with rating, popularity, sentiment and cluster into one acquisition score.

**Quality is the thread.** Better-rated anime reach bigger audiences (Spearman 0.68), have more loyal fans, and are far more likely to become franchises: 47% of originals rated 8+ did, against 7% of those rated under 6.

**Final Top 10:** Fullmetal Alchemist, Great Teacher Onizuka, Gintama, Clannad, Bakuman., Kuroshitsuji, Haikyuu!!, Nichijou, Cowboy Bebop and Saiki Kusuo no Ψ-nan, all from the Mainstream Hit cluster.

**Priority franchise investments:** **Fullmetal Alchemist**, **Great Teacher Onizuka** and **Gintama**, the only three franchises that make the Top 10 in at least 75% of 20 repeated runs of the ranking.

The list differs from the one presented on Dec 7. Section 11 explains why and shows the two lists side by side.

## 1. Dataset Description

*Owner: John. Full section: [`dataset-description.md`](dataset-description.md); column definitions: [`../docs/data-dictionary.md`](../docs/data-dictionary.md).*

Three files: anime profiles (19,311 raw rows), reviews (192,112) and user profiles (81,727). Anime and reviews join on the anime id; reviews and profiles join on the username. There is no franchise, price or licensing field, so franchises are inferred from titles and "underpriced" can only be judged from audience and rating, not cost.

## 2. Data Cleaning and Preparation

*Owner: John. Full section: [`data-cleaning.md`](data-cleaning.md); notebooks `notebooks/john/02-cleaning.ipynb` and `03-features.ipynb`; code `src/capstone/clean.py`, `features.py`, with tests in `tests/`.*

- **Duplicates:** 15% of anime rows and 32% of reviews were duplicates. Cleaned: **16,216 anime**, **130,517 reviews**, **47,885 profiles**.
- **Missing values:** none filled in the cleaned tables; each column's strategy is documented. Half of all anime have no reviews, so audience is measured with `members`, not review counts.
- **Engineered features:** popularity index, small-sample-adjusted review score, 43 genre flags and a genre count, and franchise indicators (`franchise`, `franchise_size`, `franchise_members`, `is_sequel`). After the franchise-rule fix (#31), **6,315 anime (39%) belong to 1,976 franchises** with two or more entries.
- **Reproducible:** `uv run build-dataset` rebuilds both tables; 72 automated tests pass.

## 3. Exploratory Data Analysis

*Owner: Leonardo, with Yiesha's executive dashboard (section 6 of the full report). Full section: [`exploratory-data-analysis.md`](exploratory-data-analysis.md); notebooks `notebooks/leonardo/02-eda.ipynb` and `notebooks/Yiesha/03-eda-dashboard.ipynb`.*

| Relationship | Finding |
|---|---|
| Rating ↔ popularity | Strong: Spearman 0.68. Titles rated 8+ have about 4× the favorites per 1,000 members of titles rated 7–8 (0.48 vs 0.12). |
| Genre ↔ audience scores | Genres differ in both audience and franchise rate (ecchi 34%, school 32%, shounen 31%; dementia 2%). |
| Episode count ↔ ratings | Weak: Spearman 0.27. 13–26 episodes is the sweet spot (median rating 6.81, audience 9,154); single episodes are lowest (6.13, 705). |
| Popularity ↔ review volume | Strong: Spearman 0.80, so review counts mostly repeat audience size. |
| Review sentiment ↔ ratings | Moderate: 0.61 with review score, 0.40 with MAL score (titles with 10+ reviews). |

The market is a long tail: the median title has 1,840 members, the top 10% of titles hold 79% of all members, and only 3% of rated titles score 8.1+. **284 originals** are rated 8+ with an audience at least as large as a typical franchise original (14,050 members): 152 proven franchises, 84 standalone series and 48 standalone films.

## 4. Review Sentiment Analysis

*Owner: Leonardo (with Yiesha). Full section: [`sentiment-analysis.md`](sentiment-analysis.md); notebook `notebooks/leonardo/01-sentiment.ipynb`.*

All 130,517 reviews were scored sentence by sentence with VADER, with the positive cutoff tuned to 0.12 against reviewer scores (balanced accuracy 0.80, up from 0.76). Per-anime values are blended with 5 catalog-average reviews so that titles with one review cannot top the list. 8,113 anime have sentiment; the other 8,103 have no reviews and are left blank, not treated as neutral. Sentiment partly measures a show's tone: among 9–10 reviews, dark genres such as thriller and psychological read less positive than light ones.

## 5. Market Trends and Business Insights

*Owner: Yiesha. Full sections: [`market-trends.md`](market-trends.md), [`business-insights.md`](business-insights.md).*

- Title output grew from about 33 a year before 1990 to about 690 a year in 2010–14.
- Audiences peaked for 2010–14 titles (median 4,098 members). 2015–21 titles look smaller partly because they have had less time to collect members and sequels, so recent strong titles are undervalued by both measures.
- Franchise growth climbs with rating: 7% (under 6), 18% (6–7), 33% (7–8), 47% (8+).

## 6. Clustering Methodology

*Owner: Omonigho. Notebook `notebooks/omonigho/01-clustering.ipynb`; code `src/capstone/clustering.py`. Written up by John from the notebook and from code run for this report.*

- **Variables (5):** rating (`score`), popularity rank, favorites, episodes and adjusted review sentiment.
- **Preparation:** median fill for missing values, `log1p` on the skewed counts (popularity, favorites, episodes), then standardization.
- **Method:** K-Means, k tested from 2 to 10 (`evaluate_cluster_range`, `random_state=42`):

| k | 2 | 3 | 4 | **5** | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|
| Silhouette | 0.370 | 0.273 | 0.305 | **0.328** | 0.309 | 0.254 | 0.260 | 0.258 | 0.251 |

k = 5 has the best silhouette after k = 2, which only splits the catalog into "has an audience" and "doesn't". The elbow flattens after 5.

- **Comparison method:** not done. The brief asks for at least one method; issue #9 also asked for a hierarchical or DBSCAN comparison, which was not completed (see Limitations).

## 7. Cluster Findings

*Owner: Omonigho. Profile computed by John for this report with `run_clustering_pipeline(load_anime(), n_clusters=5, random_state=42)`.*

| Cluster label | Titles | Median rating | Median members | Rated 8+ | Originals that grew into a franchise | Median episodes |
|---|---|---|---|---|---|---|
| Mainstream Hit | 1,704 | 7.65 | 103,455 | 28.3% | 51% | 13 |
| Hidden Gem | 4,414 | 6.85 | 6,122 | 2.7% | 15% | 1 |
| High-Rated Niche | 1,464 | 6.56 | 16,833 | 0.9% | 26% | 5 |
| Franchise Property | 2,482 | 6.35 | 773 | 0.3% | 21% | 26 |
| Underperforming Catalog | 6,152 | 5.62 | 256 | 0.0% | 5% | 1 |

- **Mainstream Hit** is the investment cluster: highest rating, largest audience, and half of its originals became franchises. **Every title in the final Top 10 sits here.**
- **Underperforming Catalog** (38% of titles) is the clear "do not license" group.
- The other three labels do not match their contents (Leonardo's review on #10). "Franchise Property" is chosen by episode count and holds long kids' shows with small audiences; "High-Rated Niche" has a lower median rating than "Hidden Gem". Use them as rough descriptions, not as investment advice.

**Segment recommendations:** license from Mainstream Hit; skip Underperforming Catalog; screen the 4,414 Hidden Gem titles one by one for well-rated series with growing audiences rather than buying the segment as a whole.

## 8. Modeling

*Owner: Aaliyah. Notebook `notebooks/Aaliyah/Predictive_Analytics_and_Strategy.ipynb`, sections 1–3.*

- **Classification target:** a high rating, `score >= 7.04` (the top quarter). The 341 titles with no score are dropped, leaving 15,875.
- **Regression target:** franchise potential, `log1p(franchise_size)`.
- **Features (51):** episodes, start year, genre count, the 43 genre flags, the four review-sentiment columns, and `is_sequel` (classification only; it would leak the franchise-size target). Audience counts, `ranked`, the franchise columns and reviewer sub-ratings are excluded because they are the target or proxies for it.
- **Split:** 70/30, grouped by franchise so that no franchise appears in both training and test data (0 overlap).
- **Algorithms:** Logistic Regression (baseline), Decision Tree, Random Forest and Gradient Boosting for classification; Decision Tree (baseline), Random Forest and Gradient Boosting for regression.

## 9. Model Evaluation

*Owner: Aaliyah. Test-set results after the franchise fix (#31), from the notebook as re-run on Dec 8.*

| Classifier | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Logistic Regression (baseline) | 0.816 | 0.722 | 0.475 | 0.573 |
| Decision Tree | 0.825 | 0.692 | 0.585 | 0.634 |
| Random Forest | 0.850 | 0.778 | 0.592 | 0.672 |
| **Gradient Boosting** | **0.851** | 0.775 | **0.601** | **0.677** |

| Regressor (log franchise size) | RMSE | MAE | R² |
|---|---|---|---|
| Decision Tree (baseline) | 0.617 | 0.415 | 0.137 |
| Random Forest | 0.598 | 0.392 | 0.187 |
| **Gradient Boosting** | **0.588** | 0.393 | **0.216** |

- **Best classifier:** Gradient Boosting, F1 0.677 against 0.573 for the baseline. F1 is the deciding metric because only a quarter of titles are positive.
- **What predicts a high rating:** review sentiment dominates. The positive-review share and the sentiment averages are the four most important Random Forest features, followed by genre count, `is_sequel`, episodes and the shounen and drama genres.
- **Franchise size is hard to predict** (R² 0.22): genre count, episodes, start year and a few genres explain only a fifth of the variance. The franchise model is used as supporting evidence, not as a deciding score.

## 10. Strategic Recommendations: ranking system and final Top 10

*Ranking system: Aaliyah (section 3 of her notebook). Stability check: John (section 4, added at close-out).*

**Acquisition score** = 30% model probability (out-of-fold, so no title is scored by a model trained on it) + 25% cluster value + 15% within-genre review sentiment + 15% rating + 15% popularity, each scaled 0–1. Franchises are ranked by their best entry, so one franchise cannot fill several places. Changing the weights keeps the overall order almost unchanged (Spearman ≥ 0.98 for all five weight scenarios), but the Top 10 overlap ranges from 6 to 8 of 10, because the scores near the top are very close.

**Stability check.** One random split picks the best model and one fixed fold order produces the probabilities, so the Top 10 changed with every code fix. We repeated the whole ranking over **20 seeds** and ranked franchises by their **mean** acquisition score. Gradient Boosting was the best model in 18 of the 20 seeds.

| # | Franchise (best-scoring entry) | Rating | Members | Favorites per 1K | Review sentiment | Reviews | Cluster | Entries in franchise | Mean acquisition score | In Top 10 (of 20 seeds) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Fullmetal Alchemist (*Brotherhood*, 2009) | 9.23 | 1,615,084 | 3.04 | 0.267 | 637 | Mainstream Hit | 9 | 0.970 | 100% |
| 2 | Great Teacher Onizuka (1999) | 8.71 | 456,381 | 1.40 | 0.265 | 116 | Mainstream Hit | 1 | 0.957 | 100% |
| 3 | Gintama (2006) | 8.97 | 579,150 | 2.69 | 0.267 | 189 | Mainstream Hit | 20 | 0.953 | 75% |
| 4 | Clannad (*After Story*, 2008) | 8.97 | 740,101 | 3.77 | 0.230 | 597 | Mainstream Hit | 5 | 0.953 | 65% |
| 5 | Bakuman. (*3rd Season*, 2012) | 8.61 | 225,576 | 0.56 | 0.293 | 41 | Mainstream Hit | 6 | 0.952 | 65% |
| 6 | Kuroshitsuji (*Book of Circus*, 2014) | 8.26 | 225,878 | 0.37 | 0.246 | 38 | Mainstream Hit | 7 | 0.951 | 60% |
| 7 | Haikyuu!! (2014) | 8.62 | 684,654 | 1.49 | 0.286 | 197 | Mainstream Hit | 13 | 0.951 | 50% |
| 8 | Nichijou (2011) | 8.50 | 497,276 | 1.55 | 0.310 | 175 | Mainstream Hit | 3 | 0.951 | 45% |
| 9 | Cowboy Bebop (1998) | 8.81 | 930,311 | 2.58 | 0.256 | 361 | Mainstream Hit | 4 | 0.950 | 60% |
| 10 | Saiki Kusuo no Ψ-nan (2016) | 8.50 | 306,640 | 1.08 | 0.300 | 79 | Mainstream Hit | 4 | 0.949 | 30% |

Catalog medians: rating 6.37, members 1,839, review sentiment 0.193. Rating, members, favorites and sentiment are for the best-scoring entry; the license covers the whole franchise. "Model prediction score" is the mean acquisition score, which includes the model's out-of-fold probability.

**Reading the table.** Only Fullmetal Alchemist and Great Teacher Onizuka make the Top 10 in every seed. Places 3 to 15 are separated by less than 0.01, so treat the 10 as one top tier, not a strict order. All 10 are in the Mainstream Hit cluster.

**Business justification.** All 10 are rated 8.26 or higher (catalog median 6.37), have 225,000+ members (median 1,839) and have review sentiment above the catalog median (0.230 to 0.310 against 0.193). The table below adds what differs between them. "Underpriced" is an estimate: we have no prices, so a title is flagged when its audience is below the Top-10 median (538,213 members) at a similar rating, which should make it cheaper to license.

| Franchise | Why viewers will watch | Long-term value | Franchise potential | Underpriced? |
|---|---|---|---|---|
| Fullmetal Alchemist | Highest rating in the catalog (9.23); 1.6M members | 3.04 favorites per 1K, 637 reviews | Proven: 9 entries | No: the largest audience in the list |
| Great Teacher Onizuka | 8.71, 456K members | Top 10 in all 20 seeds; 43 episodes | Untapped: the only anime entry in its franchise, the profile the EDA links to future franchises | Yes |
| Gintama | 8.97, 579K members | 201 episodes of catalog depth | Proven: 20 entries, the largest franchise in the list | No |
| Clannad | 8.97, 740K members | Most loyal fans in the list (3.77 favorites per 1K) | 5 entries | No |
| Bakuman. | 8.61, 226K members | Third season still rated 8.61 | 6 entries | Yes |
| Kuroshitsuji | 8.26, 226K members | Later entries rate higher than the 2008 original (7.91 → 8.25–8.36), so the franchise is improving | 7 entries | Yes |
| Haikyuu!! | 8.62, 685K members | 197 reviews, sentiment 0.286 | 13 entries | No |
| Nichijou | 8.50, 497K members | Most positive reviews in the list (0.310) | 3 entries; room to grow | Yes |
| Cowboy Bebop | 8.81, 930K members | 2.58 favorites per 1K; a 1998 title that still has 930K members | 4 entries | No |
| Saiki Kusuo no Ψ-nan | 8.50, 307K members | 120 episodes; sentiment 0.300 | 4 entries | Yes |

**Priority franchise investments.** Fullmetal Alchemist, Great Teacher Onizuka and Gintama are the only franchises that make the Top 10 in at least 15 of 20 seeds. Together they cover a proven blockbuster (Fullmetal Alchemist), an untapped series ready for new entries (Great Teacher Onizuka) and the deepest existing franchise (Gintama, 20 entries).

## 11. What changed since the Dec 7 presentation

The board presentation on Dec 7 used the ranking at commit `4e7a9e0`. Three changes after it moved the list:

1. **Leakage fixes (#33, merged Dec 8).** The Dec 7 model still used reviewer sub-ratings, which are proxies for the rating target, and scored titles with a model that had trained on 70% of them, which inflated their scores. #33 removed both.
2. **Franchise fix (#31, merged Dec 8).** Merging 45 split franchises (for example the five Gintama groups) changed which titles fell into training and test data, and that alone replaced 7 of the 10 picks.
3. **Stability check (this report).** Because single runs disagreed, the final list is the average over 20 seeds.

| Dec 7 rank | Presented title | Final rank | In Top 10 (of 20 seeds) |
|---|---|---|---|
| 1 | Fullmetal Alchemist: Brotherhood | 1 | 100% |
| 2 | Gintama | 3 | 75% |
| 3 | Kimi no Na wa. | 18 | 10% |
| 4 | Steins;Gate | 34 | 15% |
| 5 | Sen to Chihiro no Kamikakushi | 50 | 0% |
| 6 | Monogatari Series: Second Season | 40 | 0% |
| 7 | Clannad: After Story | 4 | 65% |
| 8 | Cowboy Bebop | 9 | 60% |
| 9 | Haikyuu!! | 7 | 50% |
| 10 | Great Teacher Onizuka | 2 | 100% |

Dec 7 priority three: Fullmetal Alchemist: Brotherhood, Gintama, Steins;Gate. Final: Fullmetal Alchemist, Great Teacher Onizuka, Gintama. New in the final Top 10: Bakuman., Kuroshitsuji, Nichijou and Saiki Kusuo no Ψ-nan.

**Net effect:** 6 of the 10 presented titles remain in the final Top 10, and Fullmetal Alchemist stays #1. In the priority three, Great Teacher Onizuka replaces Steins;Gate, which ranks #34 in the final ranking. The presentation's headline findings (quality drives audience and franchise growth; every pick is a Mainstream Hit) are unchanged.

## 12. Limitations

- **No cost data.** "Underpriced" is judged only from rating and audience against the franchise median, not from licensing prices.
- **Franchises come from title matching.** The #31 fix joined Gintama and the *Zoku*, *San* and *Shi* sequels, but differently named entries still split (the Monogatari seasons; "K-On!" and "K-On!!").
- **Half the catalog has no reviews**, so sentiment describes the reviewed half only.
- **Clustering:** no hierarchical or DBSCAN comparison was run (#9), and three of the five cluster labels don't match their contents (#10).
- **Close scores.** The top acquisition scores sit within about 0.02 of each other; small changes reorder places 3 to 15.
- **Snapshot data** (about 2020). Recent titles have had less time to build audiences and sequels.

## 13. Contributions

| Member | Role | Delivered |
|---|---|---|
| John Pierre (`jpierre-7`) | Data Engineering & Acquisition Analyst; coordinator | Project scaffold and data download (#2), data dictionary (#3), cleaned dataset (#4), engineered features (#5), Dataset Description and Data Cleaning sections, board presentation, close-out (stability check, this report and memo) |
| Leonardo Chica (`leonardochica`) | Market Intelligence & Visualization Analyst | Review sentiment analysis (#6), EDA with 16 charts (#7), EDA and sentiment report sections, franchise-rule audit that led to #28, cluster-label review on #10 |
| Yiesha (`Ycole90`) | Market Intelligence & Visualization Analyst | Executive dashboard (#8), Business Insights and Market Trends sections, franchise-rule fix (#28 via #31) |
| Omonigho Egbo (`omonigho-egbo-15`) | Consumer Segmentation & Clustering Analyst | Clustering module, notebook and figures (#24, #29), cluster archetype labels |
| Aaliyah (`Liyaph`) | Predictive Analytics & Acquisition Strategist | Target definition and baselines (#11), model comparison and feature importance (#12), strategic ranking system and weight sensitivity (#13), leakage fixes (#32, #33) |

---

## Investment Recommendation Memo

**To:** Streaming service executive · **From:** ITDS 2373 data mining consulting team · **Date:** December 8, 2026
**Subject:** Which 10 anime to license, and which 3 to invest in as franchises

**Recommendation.** License these 10 franchises from MyAnimeList, all from the "Mainstream Hit" segment (1,704 of 16,216 titles; median rating 7.65, median audience 103,455):

1. **Fullmetal Alchemist** (priority): 9.23 rating, 1.6M members
2. **Great Teacher Onizuka** (priority): 8.71, 456K
3. **Gintama** (priority): 8.97, 579K
4. **Clannad**: 8.97, 740K
5. **Bakuman.**: 8.61, 226K
6. **Kuroshitsuji**: 8.26, 226K
7. **Haikyuu!!**: 8.62, 685K
8. **Nichijou**: 8.50, 497K
9. **Cowboy Bebop**: 8.81, 930K
10. **Saiki Kusuo no Ψ-nan**: 8.50, 307K

**Priority franchise investments.** *Fullmetal Alchemist*: the highest-rated title in the catalog with the largest audience in the list and 9 entries already, so lowest risk. *Great Teacher Onizuka*: Top 10 in every run of our ranking, yet a single anime series, so new seasons or a remake are open territory. *Gintama*: 20 entries and 201 episodes, the deepest catalog, with loyal fans (2.69 favorites per 1,000 members).

**Data-driven justification.** Each pick is rated 8.26+ (typical title: 6.37), has 225,000+ members (typical: 1,839) and has above-median review sentiment. Our Gradient Boosting model predicts a high rating with F1 0.68 (baseline 0.57), using review sentiment, genre and format, not audience size. The final list averages 20 repeated runs, so it does not depend on one random split.

**Expected benefits.**
- **Audience:** better-rated anime reach bigger audiences (rank correlation 0.68).
- **Retention:** titles rated 8+ have about 4× the fan loyalty of titles rated 7–8.
- **Franchise upside:** 47% of originals rated 8+ grew into franchises, against 7% of those rated under 6.

**Potential risks.**
- **Cost unknown:** no licensing prices were available. Bakuman., Kuroshitsuji, Nichijou, Saiki Kusuo and Great Teacher Onizuka look cheaper because their audiences are smaller; confirm with quotes.
- **Close scores:** places 3 to 15 differ by under 0.01, so Nana, Mushishi or Death Note are near-equal substitutes if a deal fails.
- **Franchise growth is hard to predict** (our best model explains 22% of it), and franchises were inferred from titles.
- **Data age:** the snapshot is from about 2020, and only half the catalog has reviews.

*Details: sections 7–11 of this report. This list supersedes the Dec 7 board presentation (section 11).*
