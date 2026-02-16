
## Part 1: Extract and Load Questions

### Question (a): Data Heterogeneity

My pipeline integrates three different data types:

**Structured Data - Kaggle Renewable Energy Dataset**

This is straightforward tabular data. Each row is an observation, each column has a consistent type. For example:
```
Year | Country | Energy_Type | Capacity_MW
2023 | USA     | Solar      | 12500.5
2023 | USA     | Wind       | 8900.3
```

It loads cleanly into pandas, perfect for statistics and aggregations. The rigid structure makes it ideal for SQL databases and numerical analysis.

**Semi-Structured Data - NewsData.io API**

The news API returns JSON with optional and nested fields:
```json
{
  "title": "Solar Energy Breakthrough",
  "creator": ["John Smith", "Mary Johnson"],
  "category": ["science", "environment"]
}
```

Different articles have different numbers of creators and categories. Some fields are missing entirely. This flexibility is useful for APIs but requires defensive programming - I had to use `.get()` methods everywhere to avoid errors when fields don't exist.

**Time-Series Data - Google Trends & Yahoo Finance**

While technically structured, time-series data has unique properties. Order matters - you can't shuffle rows. Gaps are meaningful (markets close on weekends). For example:
```
Date       | Ticker | Close
2024-02-09 | TSLA   | 245.30  (Friday)
[weekend gap]
2024-02-12 | TSLA   | 248.90  (Monday)
```

This requires different handling - forward-filling for missing dates, respecting temporal dependencies.

The article content from NewsData.io is the closest to unstructured data - free-form text of varying length that would need NLP processing to extract insights.

---

### Question (b): Extraction Challenges

**NewsData.io Rate Limiting**

The free tier gives 200 credits/day, 10 credits per page. I burned through my quota during testing. Solution: limited to 2 pages per run and stored data immediately to avoid re-fetching. Added a hard `max_pages` limit to prevent accidents.

**Google Trends 429 Errors**

No official rate limit documentation, but after 3-4 rapid requests I got HTTP 429 errors. Fixed by adding 3-second delays between batches of keywords. Trades speed for reliability - worth it.

**Inconsistent API Responses**

NewsData.io fields aren't always present. Some articles have `"creator": ["John"]`, others have `"creator": null`, others have `"creator": []`. Had to handle all three cases:
```python
'creator': ', '.join(article.get('creator', [])) if article.get('creator') else None
```

**Kaggle Dataset Memory Issues**

18MB file with mixed data types caused pandas warnings. Used `low_memory=False` which reads the whole file before inferring types. More memory but avoids type errors.

**Yahoo Finance Gaps**

Stock data has natural gaps (weekends, holidays). For visualizations I kept the gaps. For analysis I used forward-fill then backward-fill to handle edge cases without inventing data.

**Authentication Management**

Started with hardcoded keys (bad practice). Switched to `.env` file with python-dotenv. Code is now shareable and secure.

The pattern: real-world data engineering means handling uncertainty and making pragmatic trade-offs.

---

### Question (c): Storage Justification

I store data in both CSV and JSON because they serve different purposes:

**CSV Advantages:**
- Opens in Excel - anyone can view it
- Smaller file size (newsdata: 14KB CSV vs 17KB JSON)
- Fast pandas loading
- Database-ready format

**JSON Advantages:**
- Preserves nested structure (multiple creators, categories)
- Flexible schema (different articles can have different fields)
- Native web format
- Maintains data types (number vs string vs boolean)

**When I use each:**

CSV for:
- Yahoo Finance data (purely tabular, no nesting)
- Analysis work (pandas prefers it)
- Sharing with non-programmers

JSON for:
- NewsData.io responses (nested arrays of creators/categories)
- Preserving API structure for debugging
- When schema might evolve

**Real example:** To create the "top sources" chart, I used CSV. But to analyze "how many articles have multiple authors," I needed JSON because CSV collapses the creator array into a string.

The ~20% storage overhead is worth it for flexibility and stakeholder access.

---

## Part 2: Transform and Analysis Questions

### Question (a): Cleaning Rationale

**NewsData.io Articles**

Duplicates: Removed by URL (same URL = same article). Kept duplicates by title since different stories can have same headlines.

Missing creators: Filled with 'Unknown' rather than empty string - makes it explicit that data is missing.

Missing description/content: Filled with empty string since they're text fields where missing and empty are functionally equivalent for concatenation.

**Kaggle Energy Dataset**

Dropped columns >50% missing: Imputing 80% of a column creates fiction, not facts. For example, "Offshore_Wind_Capacity" is 90% empty because most countries don't have offshore wind. Filling with median would create phantom wind farms.

Median imputation for numeric: Energy data has outliers (China produces 10x more than typical countries). Median is robust to this, mean isn't.

Mode for categorical: If most missing "Energy_Type" entries are in solar-dominant years, mode makes sense.

**Yahoo Finance**

Forward-fill then backward-fill: Carries last known stock price forward (realistic for market closures). Backward-fill handles edge case of missing first values. Didn't use mean because stock prices have trends.

**Key principle:** I didn't remove outliers because in energy data, large values (China) are real, not errors. Small dataset means every point matters.

---

### Question (b): Visualization Insights

**Google Trends (temporal_trends.png)**

Electric vehicles dominate search interest (70-85 range) because they're consumer products. Solar panels and wind turbines are B2B.

Strong correlation between EV and renewable energy searches - people understand EVs need clean electricity. This mental link matters for policy support.

Carbon credits show lowest interest (20-30 range) - it's institutional, not consumer-facing.

Slight seasonal dip in summer (vacation), uptick Oct-Jan (holidays, COP conferences).

**News Sources (top_sources.png)**

Reuters leads with 8/20 articles. Mix of generalist (Reuters, BBC) and specialist (CleanTechnica) sources shows climate tech has gone mainstream.

No monopoly - top source only has 40% coverage. Good for balanced perspectives.

**Energy Capacity (kaggle_correlation.png)**

Clear exponential growth, not linear. Acceleration post-2015 (Paris Agreement effect?).

Variance increasing over time - leader/laggard gap widening. China, US, Germany pulling ahead.

Hockey stick shape visible - we're in the takeoff phase, not saturation.

**Stock Trends (yfinance_trends.png)**

Tesla highly volatile ($40-50 swings). NIO even more so (emerging market risk). Ford stable (EVs are only 10% of business).

All three flat over 3 months despite steady public interest - market moved from hype to "prove it" phase.

**Cross-cutting insight:** Public interest in EVs is stable but stock prices are flat. Gap between consideration and conversion. People research EVs but don't buy (price, range anxiety).

---

### Question (c): Visualization Critique

**Temporal Trends Limitations:**

- Five overlapping lines create clutter
- Y-axis "Interest Index 0-100" isn't explained (it's relative popularity, not absolute searches)
- No annotations for spikes (what caused November bump?)
- Missing absolute numbers (is 70/100 = 1M or 100M searches?)

**Improvements:**
- Technical audience: Add confidence intervals, correlation heatmap, statistical tests
- Business audience: Reduce to 2-3 lines, add event annotations ("COP28 Conference"), trend lines with growth rates

**Top Sources Limitations:**

- Only 20 articles - small sample
- No indication if sources are credible
- Missing temporal dimension (one day or spread over time?)
- Counts vs percentages

**Improvements:**
- Technical: Error bars (binomial confidence intervals), chi-square test
- Business: Horizontal bars (longer labels), source logos, group by type (wire service vs specialist)

**Energy Correlation Limitations:**

- 100k+ points create overplotting blob
- No trend line or R²
- Outliers not labeled (can't identify China)
- Units unclear (MW? GW?)

**Improvements:**
- Technical: Hexbin plot for density, regression stats, annotated outliers
- Business: Simplified trend line, forecast, intuitive units ("enough to power X homes")

**Stock Trends Limitations:**

- No benchmark (S&P 500)
- Absolute prices mislead (Tesla $250 vs Ford $12)
- No volume indicator
- 3-month window arbitrary

**Improvements:**
- Technical: Volume subplot, Bollinger Bands, moving averages
- Business: Normalize to percentage returns ("$100 invested"), add S&P 500, annotate earnings

**General lesson:** Technical audiences need depth. Business audiences need clarity. My visualizations lean technical (appropriate for this assignment) but would need business versions in industry.

---

## Closing Thoughts

Data engineering is about decisions more than code. Every choice (storage format, cleaning strategy, visualization type) requires understanding both technical constraints and real-world context.

Key lessons:
- Data doesn't speak for itself - needs interpretation
- Multiple formats serve different stakeholders
- Domain knowledge prevents nonsense (like phantom wind farms)
- Production readiness (env variables, error handling) isn't optional

This pipeline demonstrates the complete ELT lifecycle: messy extraction → structured storage → cleaned data → actionable insights.