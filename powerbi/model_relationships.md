# Power BI Semantic Model Relationships

Use a star-schema layout and keep fighter-level analysis on the fighter mart to avoid ambiguous joins.

## Core Relationships

| From table | From column | To table | To column | Cardinality | Cross filter | Active |
|---|---|---|---|---|---|---|
| fact_fights | event_key | dim_events | event_key | Many-to-one | Single | Yes |
| fact_fights | weight_class_key | dim_weight_classes | weight_class_key | Many-to-one | Single | Yes |
| fact_fights | method_key | dim_methods | method_key | Many-to-one | Single | Yes |
| fact_fights | location_key | dim_locations | location_key | Many-to-one | Single | Yes |
| mart_fighter_fight_results | fighter_key | dim_fighters | fighter_key | Many-to-one | Single | Yes |
| mart_fighter_fight_results | event_key | dim_events | event_key | Many-to-one | Single | Yes |
| mart_fighter_fight_results | weight_class_key | dim_weight_classes | weight_class_key | Many-to-one | Single | Yes |
| mart_fighter_fight_results | method_key | dim_methods | method_key | Many-to-one | Single | Yes |
| mart_active_fighters | fighter_key | dim_fighters | fighter_key | Many-to-one | Single | Yes |
| mart_fighter_current_form | fighter_key | dim_fighters | fighter_key | Many-to-one | Single | Yes |
| mart_recent_fights | event_key | dim_events | event_key | Many-to-one | Single | Yes |

## Modeling Notes

- Do not create all possible `fact_fights` to `dim_fighters` relationships as active relationships. Red fighter, blue fighter, winner and loser are role-playing relationships and will create ambiguity.
- Use `mart_fighter_fight_results` for fighter pages, rankings, win rate, title success and per-fighter trend metrics.
- Use `fact_fights` for fight-grain KPIs such as total fights, finish rate, KO rate, submission rate and average fight time.
- Use `mart_historical_trends` for moving averages and year-level history.
- Use `mart_data_freshness` for the report freshness banner.
