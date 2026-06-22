# Full Historical Dataset Ingestion

## Recommended Sources

1. UFCStats event index and fight pages.
2. Kaggle UFC historical CSV as a fast bootstrap source.
3. Manual enrichment tables for country, champion lineage and geolocation.

## UFCStats Command

To extract all available completed events:

```powershell
python -m src.pipeline --source ufcstats --force
python -m src.features
python -m src.data_quality
python -m src.export_site_data
```

For development, limit the number of events:

```powershell
python -m src.pipeline --source ufcstats --limit-events 25
```

## CSV Command

If using a Kaggle or downloaded dataset:

```powershell
python -m src.pipeline --source csv --fights-csv path\to\fights.csv --fighters-csv path\to\fighters.csv
```

## Expected Raw Columns

Minimum fight-level columns:

- `event_name`
- `event_date`
- `location`
- `weight_class`
- `red_fighter`
- `blue_fighter`
- `winner`
- `method`
- `finish_round`
- `finish_time`
- `scheduled_rounds`

Recommended stats:

- `red_sig_strikes_landed`
- `red_sig_strikes_attempted`
- `blue_sig_strikes_landed`
- `blue_sig_strikes_attempted`
- `red_takedowns_landed`
- `red_takedowns_attempted`
- `blue_takedowns_landed`
- `blue_takedowns_attempted`

## Incremental Strategy

- Cache raw HTML by event and fight URL.
- Re-scrape only events not already present in raw storage.
- Keep deterministic `fight_id` generation.
- Rebuild dimensional tables after each extract.
- Run quality checks before refreshing Power BI.
