# Data Quality Rules

## Grain Rules

- `fact_fights` must contain one row per fight.
- `mart_fighter_fight_results` must contain two rows per fight.
- Dimension surrogate keys must be unique.

## Required Fields

Required fact fields:

- `fight_id`
- `event_key`
- `location_key`
- `weight_class_key`
- `method_key`
- `red_fighter_key`
- `blue_fighter_key`

## Validity Rules

- `elapsed_seconds <= scheduled_seconds`
- Significant strikes landed cannot exceed attempts.
- Takedowns landed cannot exceed attempts.
- Winner must be red fighter, blue fighter, draw, no contest or unknown.
- Event dates must parse successfully.

## Automation

Run:

```powershell
python -m src.data_quality
```

Outputs:

- `reports/data_quality_report.md`
- `reports/data_quality_report.json`
