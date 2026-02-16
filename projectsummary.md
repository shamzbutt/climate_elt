# Climate Technology ELT Pipeline - Project Summary


## Thematic Focus: Climate Technology

I chose Climate Technology because it combines urgent global challenges with rapid innovation. This project explores how different data types - news sentiment, public interest, infrastructure capacity, and financial markets - together tell the story of the renewable energy transition.

## Data Sources

**1. NewsData.io API** - 20 news articles (semi-structured JSON with optional fields)

**2. Kaggle Dataset** - 105k rows of renewable energy data (47 columns, structured CSV)

**3. Google Trends** - 52 weeks of search interest for climate tech keywords

**4. Yahoo Finance** - 195 days of EV stock prices (Tesla, NIO, Ford)

## Pipeline Architecture

Modular ELT design: each data source has its own extraction module, orchestrated by `run_pipeline.py`. Data flows through three storage tiers:
- **raw/** - Original extracted data (backup)
- **processed/** - Initial transformations
- **cleaned/** - Analysis-ready datasets

Stored in both CSV (analysis) and JSON (structure preservation). This separation makes the code maintainable and testable.

## Technical Achievements

**Robust error handling** - Manages API rate limits and network failures gracefully

**Dual-format storage** - CSV for analysis, JSON preserves nested structures

**Context-aware cleaning** - Median for numeric outliers, mode for categorical, forward-fill for time-series gaps

**Production practices** - Environment variables, modular code, comprehensive documentation

## Key Insights

**Public interest vs reality** - US dominates search trends and media, but China leads in actual renewable capacity

**EV interest stable, stocks flat** - Consistent 80/100 search interest but declining stock prices. Market concerns despite public demand.

**Exponential growth** - Renewable capacity accelerating post-2015, with widening gap between leader and laggard countries

**Media concentration** - Reuters produced 40% of climate tech articles, raising questions about narrative diversity

## Technical Challenges

**Rate limiting** - NewsData.io limited to 200 credits/day. Fixed with pagination controls and local caching.

**Format inconsistencies** - API fields sometimes missing. Used defensive programming (`.get()` with defaults).

**Memory issues** - 105k-row dataset caused dtype warnings. Applied `low_memory=False` flag.

**Missing data** - Different strategies per source: median (numeric), mode (categorical), forward-fill (time-series).

## AI/ML Applications

**Sentiment Analysis** - Clean news corpus for climate tech sentiment classifiers

**Time-Series Forecasting** - Trends + stock data ready for LSTM/Prophet models

**Anomaly Detection** - Normalized data for outlier detection in energy patterns

**Feature Engineering** - Standardized timestamps enable multi-modal predictive models

Cleaned data structure (no nulls, consistent dates, validated types) saves hours of preprocessing.

## Lessons Learned

**Data engineering is about decisions** - Every cleaning choice trades data loss against quality

**Multiple formats serve different needs** - CSV for human analysis, JSON for structure

**Domain knowledge prevents errors** - Knowing offshore wind is coastal-only prevented bad imputation

**Production readiness isn't optional** - Env variables, error handling, and docs make code shareable

## Future Directions

If continued: (1) automated daily updates with Airflow, (2) predictive models for capacity forecasting, (3) satellite imagery integration for validation, (4) real-time dashboard deployment.

The pipeline demonstrates the complete ELT lifecycle: messy extraction → structured storage → cleaned data → actionable insights.

---
