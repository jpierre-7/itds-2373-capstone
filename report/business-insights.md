# Business Insights: Anime Acquisition Strategy

## Business Objective

The objective of this analysis is to identify
characteristics associated with successful anime
and provide data-driven recommendations for
content acquisition and franchise investment.

## Key Business Insights

### 1. High Audience Ratings

The median anime rating is 6.37, while titles
rated 8.1 or higher represent the top 3% of
rated anime.

The streaming service should prioritize highly
rated titles while also considering popularity
and audience engagement.

Supporting Evidence: Charts 1 and 4.

### 2. Audience Reach and Popularity

Anime ratings and audience size have a positive
Spearman correlation of 0.68.

The company should balance established hits
with highly rated titles that have opportunities
for audience growth.

Supporting Evidence: Charts 2, 4, and 16.

### 3. Genre Performance

Shounen, romance, supernatural, mystery, and
school demonstrate attractive performance
across ratings or audience reach.

The streaming service should consider these
genres when developing a diverse and
competitive anime catalog.

Supporting Evidence: Charts 3, 5, and 6.

### 4. Optimal Episode Count

Anime containing 13–26 episodes have the
highest median ratings and audience sizes
among the episode count categories.

Seasonal anime should be considered when
evaluating potential acquisitions.

Supporting Evidence: Chart 7.

### 5. Audience Engagement and Fan Loyalty

Anime rated 8 or higher receive more favorites
per 1,000 members than lower-rated titles
among anime with at least 10,000 members.

The company should consider favorites as an
additional indicator of audience loyalty.

Review counts should be interpreted carefully
because of data collection limitations.

Supporting Evidence: Charts 8 and 9.

### 6. Positive Review Sentiment

Higher average review scores are generally
associated with more positive review sentiment.

Sentiment analysis can provide additional
insight into audience satisfaction and
support acquisition decisions.

Supporting Evidence: Chart 10.

### 7. Franchise Growth Potential

The percentage of original anime that developed
into franchises increases with audience ratings:

| Original Rating | Franchise Growth Rate |
|-----------------|-----------------------|
| Below 6         | 7%                    |
| 6–7             | 17%                   |
| 7–8             | 32%                   |
| 8 or higher     | 47%                   |

Highly rated original anime should be considered
for long-term franchise investment opportunities.

These results are preliminary and depend on
the accuracy of the franchise classification.

Supporting Evidence: Chart 13.

## Strategic Recommendations

- Prioritize highly rated anime with strong
  audience engagement.
- Balance established hits with potential
  growth opportunities.
- Target genres with strong ratings and
  audience reach.
- Consider seasonal anime with 13–26 episodes.
- Evaluate fan loyalty and review sentiment.
- Identify highly rated originals with
  franchise expansion potential.

## Data Limitations

- MyAnimeList membership does not directly
  represent streaming viewership.
- Review counts are affected by data collection
  limitations.
- Correlation does not establish causation.
- Actual licensing costs, revenue, and
  subscriber retention data are unavailable.
- Franchise classification may require
  additional validation.

## Conclusion

Successful anime tend to demonstrate strong
audience ratings, popularity, engagement,
and franchise potential.

By combining these characteristics, the
streaming service can make more informed
acquisition decisions and identify potential
long-term investment opportunities.

## Source

MyAnimeList dataset and Ticket #7 Exploratory
Data Analysis. Supporting visualizations are
included in the Ticket #8 Executive Visual
Dashboard (03-eda-dashboard.ipynb).

## 6. Executive Dashboard and Business Implications

_Ticket #8 — Market Intelligence & Visualization_

The exploratory data analysis was consolidated
into an executive dashboard containing 12 key
visualizations with supporting business insights.

The dashboard identifies the following
characteristics associated with successful anime:

- High audience ratings and strong popularity.
- Genres with strong audience reach and ratings.
- Seasonal formats containing 13–26 episodes.
- Strong audience engagement and fan loyalty.
- Positive review sentiment.
- Long-term franchise growth potential.

### Business Application

The streaming service should balance established
hits with highly rated titles that demonstrate
potential for audience growth.

The analysis identifies 146 titles within the
potential underpriced zone. However, actual
licensing costs are unavailable, so these titles
should be treated as acquisition leads rather
than confirmed undervalued investments.

Franchise investment decisions should consider
audience ratings, popularity, and fan loyalty.
Franchise classifications must also be validated
following the correction tracked in Ticket #28.

### Supporting Deliverables

- Executive Visual Dashboard:
  `03-eda-dashboard.ipynb`
- Business Insights Report:
  `report/business-insights.md`

These deliverables translate the exploratory
findings from Ticket #7 into actionable business
recommendations for content acquisition and
franchise investment.