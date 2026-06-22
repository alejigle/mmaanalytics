# Production Roadmap

## Phase 1: Portfolio Completion

- Run full historical UFCStats extraction.
- Validate all dimensions and marts.
- Build Power BI PBIX using included assets.
- Publish static site to GitHub Pages.

## Phase 2: Analytics Engineering

- Add dbt-duckdb execution.
- Add CI checks for Python tests, data quality and dbt tests.
- Add data contracts for raw CSV schemas.
- Add lineage documentation.

## Phase 3: Enrichment

- Official champion lineage.
- Fighter nationality, birthplace, gym and stance validation.
- City-level geocoding.
- Betting odds and rankings.

## Phase 4: Machine Learning

- Pair red and blue fighter historical features into one fight-level row.
- Use temporal cross-validation.
- Evaluate winner, KO, submission and decision targets.
- Add calibration curves and SHAP explanations.

## Phase 5: Deployment

- Schedule ingestion after each UFC event.
- Refresh Power BI Service dataset.
- Publish reports and model artifacts.
- Monitor data quality drift.
