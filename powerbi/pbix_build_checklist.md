# PBIX Build Checklist

## 1. Import Data

- Run `.\scripts\prepare_powerbi_assets.ps1` from the repo root.
- Use `data/processed/*.csv` or connect to `data/warehouse/ufc_analytics.duckdb` through ODBC.
- Import all dimensions, `fact_fights`, `mart_fighter_fight_results` and advanced marts.
- Import current-state marts: `dim_fighter_status`, `mart_active_fighters`, `mart_recent_fights`, `mart_fighter_current_form`, `mart_data_freshness`.

## 2. Model Relationships

- `fact_fights[event_key]` -> `dim_events[event_key]`
- `fact_fights[weight_class_key]` -> `dim_weight_classes[weight_class_key]`
- `fact_fights[method_key]` -> `dim_methods[method_key]`
- `fact_fights[location_key]` -> `dim_locations[location_key]`
- `mart_fighter_fight_results[fighter_key]` -> `dim_fighters[fighter_key]`
- `mart_fighter_fight_results[event_key]` -> `dim_events[event_key]`
- `mart_fighter_fight_results[weight_class_key]` -> `dim_weight_classes[weight_class_key]`
- `mart_fighter_fight_results[method_key]` -> `dim_methods[method_key]`

Use `mart_fighter_fight_results` for fighter-level measures to avoid ambiguous relationships from `fact_fights` to `dim_fighters`.

## 3. Apply Theme

Import `powerbi/theme/mma_analytics_theme.json`.

## 4. Create Measures

Copy measures from `powerbi/dax_measures.md`.

## 5. Build Pages

Use `powerbi/page_wireframes.md` as the page blueprint.

## 6. QA

- Compare Power BI totals against `vw_executive_kpis`.
- Compare React dashboard totals: ESPN fights, deep stats fights, active fighters and coverage date.
- Check slicer interactions.
- Validate no double-counting when filtering by fighter.
- Add metric tooltips with business definitions.
- Add a freshness indicator using `mart_data_freshness[freshness_status]`.
- Confirm `.pbix`, `data/processed`, `data/warehouse` and `frontend/dist` remain ignored by Git.
