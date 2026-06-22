# Build the PBIX in Power BI Desktop

This folder is a public-safe Power BI starter kit. The `.pbix` file itself is intentionally not committed because it is a binary local artifact.

## 1. Regenerate Local Data

From the repo root:

```powershell
.\scripts\prepare_powerbi_assets.ps1
```

This regenerates `data/processed/*.csv`, refreshes the DuckDB warehouse and keeps those local outputs ignored by Git. It does not overwrite `frontend/public/data.json` or `site/data.js` unless you explicitly pass `-ExportSiteData`.

## 2. Open Power BI Desktop

Create a blank report.

## 3. Import Theme

Go to:

`View > Browse for themes`

Import:

`powerbi/theme/mma_analytics_theme.json`

## 4. Import CSV Tables

Recommended method:

1. Open `powerbi/power_query_m/load_processed_csvs.pq`.
2. Replace `C:\path\to\mma-analytics-dashboard\` with your local repo path.
3. In Power BI Desktop, use `Get Data > Blank Query`.
4. Open `Advanced Editor`.
5. Paste the query.
6. Create each returned table from the query output, or copy the `LoadCsv` pattern per table.

Alternative method:

Use `Get Data > Text/CSV` and import all CSVs from `data/processed/`.

## 5. Create Relationships

Follow:

`powerbi/model_relationships.md`

## 6. Add Measures

Create a measure table named `Measures`, then copy the DAX from:

`powerbi/dax_measures.md`

## 7. Build Pages

Follow:

`powerbi/page_wireframes.md`

## 8. QA Before Export

- Compare total fights, events and finish rate against the React dashboard.
- Verify fighter slicers use `mart_fighter_fight_results`.
- Validate date slicers use `dim_events[event_date]` or `dim_events[event_year]`.
- Check Power BI relationships do not create many-to-many ambiguity.
- Keep the `.pbix` local unless you intentionally want to share a binary artifact outside GitHub.
