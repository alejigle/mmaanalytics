# MMA Analytics Dashboard: UFC Historical Performance Analysis

Proyecto de portafolio de nivel Senior Data Analyst / Data Engineer para analizar el rendimiento historico de peleas de MMA/UFC mediante Python, SQL, modelado dimensional y Power BI.

## Objetivo

Construir una solucion analitica end-to-end que permita responder preguntas de negocio sobre rendimiento de peleadores, tendencias historicas, estilos de finalizacion, peso competitivo, geografia del talento y exito en peleas titulares.

El entregable final es un dashboard de Power BI respaldado por un pipeline ETL reproducible, un modelo estrella y consultas SQL avanzadas.

## Preguntas de negocio

- Quienes son los peleadores mas dominantes considerando win rate, finish rate, actividad y calidad de oposicion.
- Que divisiones producen mas KOs, sumisiones y decisiones.
- Que eventos generan mas finalizaciones y mayor accion por minuto.
- Como ha cambiado la UFC por anio en volumen de eventos, duracion de peleas y metodo de victoria.
- Que paises o regiones producen mas ganadores, finalizadores y campeones.
- Que tan exitosos son los peleadores en peleas titulares y defensas de titulo.
- Que variables historicas ayudan a predecir ganador, KO o sumision.
- Que peleadores siguen activos, quienes pelearon recientemente y que tan fresco esta el dataset.

## Arquitectura

```mermaid
flowchart LR
    A["UFCStats / CSV historico / Kaggle"] --> B["Raw Zone: HTML o CSV sin transformar"]
    B --> C["Python ETL: limpieza, estandarizacion y metricas"]
    C --> D["Data Warehouse: DuckDB o PostgreSQL"]
    D --> E["Semantic Layer: vistas, DAX y dataset Power BI"]
    E --> F["Power BI Dashboard"]
    E --> J["Custom FastAPI Analytics API"]
    J --> K["React Dashboard: live API + static fallback"]
D --> G["SQL Analytics"]
C --> H["ML Dataset opcional"]
C --> I["Current Context: active roster, recent fights, freshness"]
```

## Modelo de datos

El modelo principal usa esquema estrella con `fact_fights` como tabla de hechos y dimensiones conformadas para analisis en Power BI.

```mermaid
erDiagram
    dim_fighters ||--o{ fact_fights : red_fighter
    dim_fighters ||--o{ fact_fights : blue_fighter
    dim_fighters ||--o{ fact_fights : winner
    dim_fighters ||--o{ fact_fights : loser
    dim_events ||--o{ fact_fights : event
    dim_weight_classes ||--o{ fact_fights : weight_class
    dim_methods ||--o{ fact_fights : method
    dim_locations ||--o{ fact_fights : location

    dim_fighters {
        int fighter_key PK
        string fighter_id
        string fighter_name
        string stance
        string country
    }

    dim_events {
        int event_key PK
        string event_name
        date event_date
        int event_year
    }

    dim_weight_classes {
        int weight_class_key PK
        string weight_class
        string gender
        int upper_limit_lbs
    }

    dim_methods {
        int method_key PK
        string method
        string method_group
        boolean is_finish_method
    }

    dim_locations {
        int location_key PK
        string city
        string country
        string location_text
    }

    fact_fights {
        string fight_id PK
        int event_key FK
        int weight_class_key FK
        int method_key FK
        int location_key FK
        int red_fighter_key FK
        int blue_fighter_key FK
        int winner_fighter_key FK
        int loser_fighter_key FK
        boolean is_title_fight
        boolean is_finish
        boolean is_ko
        boolean is_submission
        int elapsed_seconds
    }
```

## KPIs principales

- Win Rate
- Finish Rate
- Knockout Rate
- Submission Rate
- Average Fight Time
- Title Fight Success Rate
- Significant Strikes per Minute
- Takedown Accuracy
- Title Defenses

## Paginas del dashboard

1. Executive Overview
2. Fighter Analysis
3. Weight Class Analysis
4. Event Analytics
5. Geographic Analysis
6. Historical Trends

## Estructura del repositorio

```text
.
|-- api/
|-- data/
|   |-- raw/
|   |-- interim/
|   |-- processed/
|   |-- warehouse/
|   |-- enrichment/
|   `-- sample/
|-- dbt/
|-- docs/
|-- notebooks/
|-- powerbi/
|-- reports/
|-- scripts/
|-- frontend/
|-- site/
|-- sql/
|-- src/
`-- tests/
```

## Quickstart

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m src.pipeline --source sample
python -m src.features
python -m src.data_quality
python -m src.ml_model
python -m src.export_site_data
```

This project does not require private API keys. Keep real `.env` files, raw dumps,
local DuckDB files, trained binary models and frontend build artifacts out of Git.
See `docs/github_publication_checklist.md` before publishing the repository.

El sample incluido se puede regenerar con:

```powershell
python scripts/generate_deep_stats_sample.py
```

Ese generador crea un demo deep-stats de 100 peleas: 20 por Lightweight, Welterweight, Middleweight, Heavyweight y Women's Bantamweight.

El pipeline genera archivos procesados en `data/processed/` y un warehouse local DuckDB en `data/warehouse/ufc_analytics.duckdb`.

## Frontend React de portafolio

La version principal de la pagina esta en `frontend/`. Es una app React + Vite con estetica tipo UFC command center, comparador de peleadores activos, frescura ESPN, filtros analiticos, deep stats por division y narrativa de entrevista.

```powershell
cd frontend
npm install
npm run dev
npm run build
```

Datos visuales del frontend:

- `frontend/public/data.json`: generado por `python -m src.export_site_data`.
- `src/export_site_data.py`: script para regenerar KPIs, rankings, perfiles activos, deep stats y graficas despues de correr el ETL.

## Custom Analytics API

El frontend ya no depende directamente de una API externa. Primero intenta leer una API propia en `api/` y, si no esta corriendo, cae automaticamente al archivo estatico `frontend/public/data.json`.

```powershell
pip install -r requirements.txt
.\scripts\run_api.ps1
cd frontend
npm install
npm run dev
```

Endpoints principales:

- `GET /api/health`: salud del servicio, version del dataset y conteos.
- `GET /api/project-data`: payload completo usado por React.
- `GET /api/fights`: peleas filtrables por anio, division, metodo/status y pais.
- `GET /api/fighters/active`: perfiles destacados de peleadores activos.
- `GET /api/matchup`: comparador API para probabilidad estimada de victoria.
- `GET /api/live`: Server-Sent Events para refrescar el dashboard cuando cambia el dataset local.
- `POST /api/refresh`: recarga `frontend/public/data.json` desde disco.

Para simular actualizacion en tiempo real, regenera el data mart y la API notificara a React por SSE:

```powershell
python -m src.export_site_data
```

La version anterior se mantiene en `site/index.html` como fallback estatico sin dependencias externas.

Datos visuales del fallback estatico:

- `site/data.js`: generado desde `data/processed/`.
- `src/export_site_data.py`: script para regenerar KPIs, rankings y graficas despues de correr el ETL.

## Power BI Desktop

La carpeta `powerbi/` incluye el starter kit para construir el PBIX local:

- tema oscuro estilo UFC,
- plantilla Power Query,
- medidas DAX,
- relaciones del semantic model,
- wireframes por pagina,
- checklist de QA.

Para generar CSVs locales antes de abrir Power BI Desktop:

```powershell
.\scripts\prepare_powerbi_assets.ps1
```

Luego sigue `powerbi/build_steps_powerbi_desktop.md`.

## Comando end-to-end

En Windows:

```powershell
.\scripts\run_all.ps1 -Source sample
.\scripts\run_all.ps1 -Source sample -UpdateEspn
```

En entornos con `make`:

```powershell
make all
```

## Fuentes sugeridas

- UFCStats: estadisticas oficiales por evento, pelea y peleador.
- Kaggle: datasets historicos precompilados de UFC/MMA para acelerar el prototipo.
- Wikipedia/Sherdog solo como referencia auxiliar para validaciones manuales, no como fuente primaria del modelo.

## Entregables

- ETL modular en Python.
- Modelo dimensional reproducible.
- SQL avanzado con CTEs, window functions, rankings, moving averages y percentiles.
- Diccionario de datos.
- Especificacion de dashboard Power BI con DAX.
- Dataset opcional para machine learning.
- Baseline ML entrenable con split temporal.
- Marts avanzados de peleador, peso, evento, pais, tendencias y defensas de titulo.
- Marts actuales de peleadores activos, peleas recientes, forma actual y frescura del dataset.
- Reporte de calidad de datos.
- Scaffold dbt para analytics engineering.
- Pagina web interactiva lista para GitHub Pages.
- Frontend React/Vite con UI tematizada para portafolio.
- API propia en FastAPI para servir el data mart, exponer endpoints analiticos y emitir actualizaciones SSE.
- Talking points tecnicos para entrevistas.

## Habilidades demostradas

Este proyecto demuestra ingestion de datos, data cleaning, modelado dimensional, metric engineering, SQL analitico avanzado, diseno de dashboards ejecutivos, documentacion profesional y preparacion de features para machine learning.

## Datos actuales

La capa de datos actuales se alimenta desde `data/enrichment/active_fighters.csv` y desde el evento mas reciente disponible en el dataset. Para refrescar con peleas recientes:

```powershell
python -m src.pipeline --source ufcstats --limit-events 25
python -m src.export_site_data
```

Consulta la estrategia completa en `docs/current_data_strategy.md`.

## ESPN UFC historical/current feed

Tambien se incluye una integracion con ESPN UFC para cobertura historica, reciente y proxima:

```powershell
python -m src.espn_ufc --years 1993 1994 1995 1996 1997 1998 1999 2000 2001 2002 2003 2004 2005 2006 2007 2008 2009 2010 2011 2012 2013 2014 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 2025 2026
python -m src.export_site_data
```

o con el script:

```powershell
.\scripts\update_espn_current.ps1
```

Genera datos en `data/current/` y alimenta la seccion ESPN y la vista interactiva principal de `site/index.html`. Ver `docs/espn_current_feed.md`.

Con el snapshot ESPN 1993-2026, el proyecto maneja:

- 891 eventos ESPN UFC.
- 9,267 peleas ESPN UFC.
- 3,095 atletas ESPN UFC.
- Cobertura desde 1993-11-13 hasta 2026-09-05, con ultimo evento completado al 2026-06-15 en el snapshot actual.

El reporte de cobertura esta en `reports/source_coverage_report.md`.

La pagina tambien incluye:

- Comparador de aproximadamente 50 peleadores activos/destacados con foto ESPN, record, recencia, experiencia, estilo de pelea, golpes significativos por pelea, takedowns, control promedio, presion de grappling y porcentaje estimado de victoria.
- Heatmap deep-stats por division para KO/TKO, sumision y decision. Este analisis usa la capa `fact_fights`/UFCStats/CSV, no ESPN scoreboard, porque ESPN no expone metodo detallado de victoria en ese endpoint.
- Seccion de metodologia/source trust para explicar por que ESPN, DuckDB/deep stats y style priors se mantienen separados.
- Seccion de recruiter case study para defender decisiones de negocio, arquitectura, tradeoffs y explicabilidad del modelo en entrevista.
