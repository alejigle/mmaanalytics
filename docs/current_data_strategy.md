# Current Data Strategy

## Why This Layer Exists

Historical fight analytics is useful, but a portfolio project becomes stronger when it also answers current-state questions:

- Which fighters are active right now?
- Who fought recently?
- How fresh is the dataset?
- Which active fighters have momentum?
- Which historical insights still matter for current matchups?

## Added Tables

- `dim_fighter_status`: roster status, active flag, primary division and rank context.
- `mart_active_fighters`: active roster joined with career and recent-form metrics.
- `mart_recent_fights`: fights within the recent window relative to the latest event in the dataset.
- `mart_fighter_current_form`: last-three-fight form, recent win rate and relevance score.
- `mart_data_freshness`: latest event date, days since refresh and freshness status.

## Refresh Logic

For current data, run:

```powershell
.\scripts\update_espn_current.ps1
python -m src.pipeline --source ufcstats --limit-events 25
python -m src.features
python -m src.data_quality
python -m src.export_site_data
```

For a full rebuild:

```powershell
python -m src.pipeline --source ufcstats --force
```

## Active Roster Enrichment

The current implementation uses:

`data/enrichment/active_fighters.csv`

This is intentionally separate from scraped fight data because active status, roster status and rank context are business enrichments. In production, this table should be refreshed from an official or controlled source.

The site enriches that roster with `data/current/espn_ufc_fighter_activity.csv`, which updates recent fight dates and activity scores from the ESPN 1993-2026 snapshot. This prevents old warehouse samples from making active fighters look stale.

## Freshness Rule

The project marks the dataset as:

- `fresh`: latest event is within 30 days of the pipeline run date.
- `needs_refresh`: latest event is older than 30 days.

## Interview Talking Point

This layer shows that the project is not only historical reporting. It supports operational analytics by separating immutable history from current roster context and freshness monitoring.
