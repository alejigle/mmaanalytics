# Case Study: MMA Analytics Dashboard

## Executive Summary

This project builds an end-to-end analytics product for UFC historical performance. It converts raw fight data into a dimensional warehouse, exposes advanced metrics through SQL and Power BI, and provides an interactive portfolio page for non-technical review.

## Business Problem

Sports organizations need to evaluate fighter performance, event quality, division entertainment profile and geographic talent signals. Raw fight pages and CSV exports are not sufficient for decision making because they lack standardized metrics, historical rollups and semantic consistency.

## Approach

1. Define business questions and KPIs.
2. Ingest raw fight, fighter and event data.
3. Clean and standardize names, methods, weight classes, dates and locations.
4. Model the data using a star schema.
5. Build fighter, event, country and historical trend marts.
6. Publish insights through SQL, Power BI assets and a portfolio web page.
7. Prepare leakage-safe ML features for predictive modeling.

## Key Technical Decisions

- Star schema for Power BI simplicity and performance.
- Fighter-fight mart to avoid ambiguous relationships between fights and fighters.
- DuckDB as a local analytical warehouse for portfolio reproducibility.
- Python ETL for source parsing and metric engineering.
- SQL/dbt layer as optional analytics engineering extension.
- Static site for easy GitHub Pages deployment.

## Tradeoffs

- UFCStats scraping is source-sensitive because HTML can change.
- Title defenses are inferred from sequential title fight winners; official title histories may require manual validation.
- Nationality, gym and champion metadata can require enrichment beyond fight-level data.
- ML baseline is intentionally simple; production modeling needs more data, paired features and calibration.

## Findings To Present

- Finish profile differs materially by weight class.
- Fighter dominance should account for volume, finish rate, striking, grappling and title performance.
- Event quality can be measured by finishes, title fights and average action profile.
- Geographic views separate event-hosting markets from fighter-origin markets.
- Historical moving averages reduce noise in yearly finish trends.
