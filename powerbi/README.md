# Power BI Implementation Guide

## Dataset

Importar las tablas desde `data/processed/` o conectar a `data/warehouse/ufc_analytics.duckdb` mediante conector ODBC si se configura DuckDB en el equipo.

Para preparar los CSV locales:

```powershell
.\scripts\prepare_powerbi_assets.ps1
```

Los CSVs, DuckDB local y PBIX/PBIT se mantienen fuera de Git porque son artefactos reproducibles o binarios. El script no sobrescribe `frontend/public/data.json` ni `site/data.js` salvo que uses `-ExportSiteData`.

Tablas principales:

- `fact_fights`
- `dim_fighters`
- `dim_events`
- `dim_weight_classes`
- `dim_methods`
- `dim_locations`
- `mart_fighter_fight_results`
- `mart_fighter_career_metrics`
- `mart_weight_class_metrics`
- `mart_event_metrics`
- `mart_country_metrics`
- `mart_historical_trends`
- `mart_title_defenses`
- `dim_fighter_status`
- `mart_active_fighters`
- `mart_recent_fights`
- `mart_fighter_current_form`
- `mart_data_freshness`

## Assets incluidos

- `theme/mma_analytics_theme.json`: tema visual para Power BI.
- `power_query_m/load_processed_csvs.pq`: plantilla Power Query para cargar CSVs procesados.
- `model_relationships.md`: relaciones recomendadas del semantic model.
- `build_steps_powerbi_desktop.md`: pasos exactos para construir el PBIX en Power BI Desktop.
- `page_wireframes.md`: layout sugerido de las seis paginas.
- `pbix_build_checklist.md`: checklist para construir y validar el PBIX.

## Relaciones recomendadas

- `fact_fights[event_key]` -> `dim_events[event_key]`
- `fact_fights[location_key]` -> `dim_locations[location_key]`
- `fact_fights[weight_class_key]` -> `dim_weight_classes[weight_class_key]`
- `fact_fights[method_key]` -> `dim_methods[method_key]`
- `mart_fighter_fight_results[fighter_key]` -> `dim_fighters[fighter_key]`
- `mart_fighter_fight_results[event_key]` -> `dim_events[event_key]`
- `mart_fighter_fight_results[weight_class_key]` -> `dim_weight_classes[weight_class_key]`
- `mart_fighter_fight_results[method_key]` -> `dim_methods[method_key]`

Nota: las relaciones multiples de `fact_fights` hacia `dim_fighters` deben manejarse con cuidado. Para analisis por peleador, usa `mart_fighter_fight_results` como tabla principal.

## Visuales personalizados opcionales

- Sankey: para flujo weight class -> method group -> result.
- Radar chart: para perfil de peleador.
- Heatmap/matrix conditional formatting: para peso vs metodo.

## Paginas

1. Executive Overview
2. Fighter Analysis
3. Weight Class Analysis
4. Event Analytics
5. Geographic Analysis
6. Historical Trends

## Entregable recomendado

Construye localmente:

- `MMA_Analytics_Dashboard.pbix`
- Export opcional `MMA_Analytics_Dashboard.pdf`

No subas el `.pbix` a GitHub salvo que decidas compartir el binario fuera del flujo sanitizado.

## Reglas de modelado semantico

- Medidas de pelea deben calcularse desde `fact_fights`.
- Medidas de peleador deben calcularse desde `mart_fighter_fight_results`.
- Usar `dim_events[event_year]` para ejes temporales agregados.
- Usar tooltips para explicar formulas y filtros.
