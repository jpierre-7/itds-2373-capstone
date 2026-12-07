# Capstone board presentation plan, Mon Dec 7, 6 PM

John presents the anime acquisition pitch; teammates are credited on their slides. Numbers come from code that ran and is saved on main (commit 4e7a9e0) unless marked.

## Before 6 PM

1. **Done: top 3 picked.** Fullmetal Alchemist: Brotherhood, Gintama and Steins;Gate (slide 11).
2. **Done: slide 10 numbers are in.** `presentation/top10_evidence_table.py` ran on main and found all 10 titles.
3. **Don't merge #31 (franchise fix) before 6 PM.** It changes the franchise numbers (11,922 to 11,877 originals) and the EDA would need a re-run. Present today's numbers and say the fix is in review.
4. **#30 (Yiesha's dashboard) is optional for today.** It waits on two file renames. Its charts are copies of Leo's, so the deck doesn't need it.
5. **Issue #16 says speaking parts are divided and a rehearsal is done.** Since John is leading, either give each teammate one slide to speak (their slides are marked below) or tell the instructor one person is presenting for the team. Do one run-through.

## Don't show, or say carefully

- **Cluster names.** "Franchise Property" is really long-running kids shows (top example: *Lan Mao*, 3,057 episodes), and "Hidden Gem" examples are tiny titles with almost no audience. The labels come from a rule in `assign_strategic_archetypes`, not from franchise data. Say "Mainstream Hit is where all 10 picks sit" and don't sell the other labels.
- **The Top-10 order.** Acquisition scores run from 0.9619 to 0.9741, a spread of 0.012. Present them as one top tier, not a strict 1 to 10.
- **Review sentiment on the Top-10 table.** All 10 show a within-genre sentiment score of exactly 1.0 in Aaliyah's table, which looks like a quirk of how genres are grouped in that cell. Use the raw `adjusted_review_sentiment` instead: 0.22 to 0.30 for all 10, all positive.
- **Franchise size and sequel flag.** Leave both off slide 10. The current title-matching rule (issue #28) gives Monogatari Series: Second Season a franchise of 1, and flags FMA: Brotherhood as a sequel from its name alone.
- **Aaliyah's written summary (notebook cell 20).** It quotes picks "from an earlier run" (Tonari no Totoro, Dragon Ball) that don't match the printed table. Use the table.
- **The franchise-size regression.** R² is 0.157, so it barely predicts franchise growth. Mention it as a limit, not a result.

## Quick facts

- **Data:** Kaggle "Anime Dataset with Reviews – MyAnimeList" (marlesson, v1), snapshot about 2020.
- **Cleaned:** 16,216 anime (from 19,311 raw rows), 130,517 reviews (from 192,112), 47,885 reviewer profiles (from 81,727).
- **Coverage:** 50% of anime have reviews; 14% have 10+ reviews.
- **Typical title:** median rating 6.37, median 1,840 members. Only 3% are rated 8.1+.
- **Headline links (Spearman):** rating ↔ audience 0.68; popularity ↔ review count 0.80; sentiment ↔ review score 0.61 (10+ reviews).
- **Originals that grew into franchises:** 7% rated under 6, 17% rated 6–7, 32% rated 7–8, **47%** rated 8+. 17% overall of 11,922 originals.
- **Clustering:** K-Means, k = 5, silhouette 0.33.
- **Best classifier:** Random Forest, accuracy 0.869, precision 0.771, recall 0.612, F1 0.683 (baseline logistic F1 0.556).
- **Ranking weights:** model 30%, cluster 25%, sentiment 15%, rating 15%, popularity 15%.
- **Team:** John (data engineering), Leonardo and Yiesha (EDA, visuals, sentiment), Omonigho (clustering), Aaliyah (models and ranking).

## Slide outline with speaker notes

The built deck is in `presentation/board-presentation.pdf`. Chart images come from the notebook outputs on main.

### 1. Which 10 anime should we license?

- **Shows:** title, team names and roles.
- **Notes:** We're the consulting team. The ask: 10 titles that draw big audiences, have strong reviews, and can grow into franchises. Everything today comes from the data, not our taste.

### 2. How we approached it

- **Shows:** the pipeline as one row: clean → explore → cluster → predict → rank.
- **Notes:** One shared cleaned dataset, each stage built on the last. Each teammate owned a stage; I'll credit them as we go.

### 3. The data we trusted (John)

- **Shows:** small table of raw vs cleaned rows (see Quick facts). Source: `report/data-cleaning.md`.
- **Notes:** 15% of anime rows and 32% of reviews were duplicates; removed. We filled in no missing values in the cleaned tables. Half the catalog has no reviews, so we measure audience with members, not review counts. Franchises come from matching titles, since the data has no franchise field.

### 4. What makes anime successful? (Leonardo)

- **Shows:** Chart 4 (rating vs audience) and Chart 13 (franchise rate by rating), from `notebooks/leonardo/`.
- **Notes:** Quality is the thread. Better-rated shows reach bigger audiences (0.68). Fans of 8+ shows are about 4× more loyal (0.48 vs 0.12 favorites per 1,000 members). And 47% of 8+ originals became franchises, against 7% of those under 6.

### 5. Patterns in the market (Leonardo and Yiesha)

- **Shows:** Chart 7 (episode format) and Chart 6 (genre scorecard).
- **Notes:** It's a long tail: the top 10% of titles hold 79% of all members. One or two seasons (13–26 episodes) is the sweet spot: median rating 6.81, median audience 9,154. Shounen, supernatural, romance, school and seinen do well on rating, audience and franchise rate at once. Yiesha turned these into the dashboard and business insights reports.

### 6. What fans say (Leonardo)

- **Shows:** Chart 12 (what drives a reviewer's score).
- **Notes:** We scored all 130,517 reviews with VADER, sentence by sentence; it matches reviewers' verdicts with 0.80 balanced accuracy. Scores follow enjoyment (0.90), story (0.87) and characters (0.86) more than animation (0.65). Characters are what spin-offs and merchandise sell.

### 7. Which titles belong together? (Omonigho)

- **Shows:** PCA cluster plot from `notebooks/omonigho/01-clustering.ipynb` (backup: the elbow and silhouette chart).
- **Notes:** K-Means on rating, popularity, favorites, episodes and sentiment, 5 groups. The group that matters is Mainstream Hit: 1,704 titles with the highest average rating (7.68). Every one of our 10 picks sits there. The groups overlap (silhouette 0.33), so we used them as one input, not the final answer.

### 8. What predicts success? (Aaliyah)

- **Shows:** feature importance chart from `notebooks/Aaliyah/Predictive_Analytics_and_Strategy.ipynb`.
- **Notes:** Target: is a title in the top quarter by rating (score 7.04+)? Random Forest gets 87% accuracy and F1 0.68, beating the 0.56 baseline. We split train and test by franchise so no show's sequels leak between them. Top predictors: character score, review score, sound and enjoyment.

### 9. How we ranked (Aaliyah)

- **Shows:** the five weights, and the weight sensitivity chart.
- **Notes:** One acquisition score: model 30%, cluster 25%, sentiment, rating and popularity 15% each, one title per franchise. With four other weightings, the ranking barely moves (rank correlation 0.97 or higher; 7 to 9 of the top 10 stay).

### 10. The 10 titles to acquire

- **Shows:** table of the 10 with rating, members, favorites per 1,000 members and acquisition score. Leave off franchise size and the sequel flag (see Don't show).
- **Picks (in order):** Fullmetal Alchemist: Brotherhood (0.9741), Gintama (0.9690), Kimi no Na wa. (0.9683), Steins;Gate (0.9665), Sen to Chihiro no Kamikakushi / Spirited Away (0.9643), Monogatari Series: Second Season (0.9636), Clannad: After Story (0.9633), Cowboy Bebop (0.9628), Haikyuu!! (0.9625), Great Teacher Onizuka (0.9619).
- **Numbers (from `top10_evidence_table.py`, Dec 7):** ratings 8.62 to 9.23 against a catalog median of 6.37. Members 397,172 (Monogatari) to 1,615,084 (FMA:B) against a median of 1,839. Favorites per 1,000 members: Clannad: After Story 3.77, Steins;Gate 3.47, FMA:B 3.04, Gintama 2.69, Cowboy Bebop 2.58; the two films are lowest (Kimi no Na wa. 1.42, Spirited Away 0.84).
- **Notes:** All 10 are Mainstream Hits with model scores of 0.98 or higher. Every one is rated above 8.6 when the typical title sits at 6.37, and even the smallest has over 200 times the typical audience. Two are films (Kimi no Na wa., Spirited Away), with the least fan loyalty of the 10, so they're worth more for re-releases and merchandise than sequels.

### 11. Top 3 for franchise ownership

- **Our picks:** the three highest-ranked series, leaving out films, since a film is usually a complete story: **Fullmetal Alchemist: Brotherhood**, **Gintama**, **Steins;Gate**.
- **Why:** the highest acquisition scores among series, with big and loyal audiences: FMA:B 9.23 and 1.62M members (3.04 favorites per 1,000), Steins;Gate 9.11 and 1.33M (3.47), Gintama 8.97 and 579,150 (2.69).
- **Notes:** These are series with characters fans follow, which Leo's analysis ties to franchise growth.
- **Alternative angle:** for "underpriced", Leo's lead list has *Vinland Saga* (8.78, 289,086 members, started 2019, no sequel in the data). It isn't in the model's top 10, so mention it only as a watch-list idea.

### 12. Risks and next steps

- **Notes:** All 10 are already famous, so expect high licensing prices; we have no cost data. The snapshot is about 2020. Half the catalog has no reviews. Our franchise rule is a title match; a fix is in review (#31). These are associations, not proof of cause. Next: re-run with the franchise fix, add licensing costs, and score titles on data the model didn't train on.

### 13. Questions

- **Notes:** Thank the board. Hand off to Q&A.

## Q&A prep

- **Where's the data from and is it current?** MyAnimeList via Kaggle, snapshot about 2020 (only 6 titles listed for 2021). Source: `report/dataset-description.md`.
- **How did you clean it?** Removed duplicates (19,311 → 16,216 anime), dropped 2 invalid reviews, blanked 7,495 unrated sub-scores, filled in nothing in the cleaned tables. Source: `report/data-cleaning.md`.
- **Did anything fill in missing values?** The cleaned tables don't. The clustering fills missing sentiment with the median (half the titles have none), and the models fill gaps inside their training pipeline only, so the test set stays clean.
- **Why members and not review counts?** Review counts are capped by the scrape: 172 titles have exactly 20, and Hunter x Hunter (2011) has none despite over 1M members. Popularity and review count still move together (0.80). Source: `report/data-cleaning.md` section 6.
- **How is "franchise" defined?** Titles sharing a root after removing subtitles and sequel markers. It splits some (Gintama landed in 5 groups) and misses words like Zoku, San, Shi. The fix in #31 merges 45 groups (11,922 → 11,877 originals). The ranking grouped Gintama by hand.
- **Isn't the model just learning the rating?** Rank, popularity, members, favorites, review counts and franchise size are all excluded, and train/test are split by franchise with 0 overlap. What's left is mostly reviewers' sub-scores. Source: Aaliyah's notebook, cells 3 and 5.
- **How was the model score in the ranking made?** The Random Forest scored every title, including ones it trained on, so the near-1.0 scores of famous titles partly reflect training. It's 30% of the acquisition score; scoring out of sample is a next step.
- **Why accuracy 0.87 but F1 0.68?** Only about a quarter of titles are positive, so accuracy flatters. Precision 0.77 and recall 0.61 are the honest view.
- **Can you predict franchise growth?** Weakly: the best regression gets R² 0.157. Rating is the clearest signal (47% vs 7%).
- **Why K-Means with 5 clusters?** The brief names 5 kinds of groups; elbow and silhouette were checked for k = 2 to 10, and k = 5 gives silhouette 0.33.
- **Why these weights?** A judgment call, so we tested four alternatives and the ranking holds (rank correlation 0.97 to 0.99, top-10 overlap 7 to 9).
- **Why not cheaper hidden gems?** 8+ titles with tiny audiences rest on a handful of votes (43 titles, median 113 members). Leo's "underpriced zone" (8+, 1,818 to 63,298 members) has 146 titles; he names Vinland Saga first among untapped series.
- **Aren't these just the most famous shows?** Mostly, yes: all 10 have 397,172+ members against a typical 1,839, which fits the brief's large-audience goal. The trade-off is licensing price, which we have no data on; Vinland Saga is the underpriced watch-list idea.
- **Why isn't franchise size on the table?** The title-matching rule has a known bug (#28): it puts Monogatari in a franchise of 1 and flags FMA: Brotherhood as a sequel from its name. The fix is in review (#31).
- **What would you do next?** Merge the franchise fix and re-run, add licensing cost data, score titles out of sample, and check each franchise's entries by hand.
