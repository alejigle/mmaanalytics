# dbt Layer

Optional dbt scaffold for teams that want a formal SQL transformation layer on top of DuckDB.

## Setup

```powershell
pip install dbt-core dbt-duckdb
copy dbt\profiles.yml.example %USERPROFILE%\.dbt\profiles.yml
dbt debug
dbt run
dbt test
```

## Model Layers

- `staging`: light projection and naming cleanup.
- `intermediate`: reusable rollups and business logic.
- `marts`: BI-ready tables for Power BI and SQL consumers.

The Python pipeline remains the default path for the portfolio demo. dbt is included to demonstrate production-style analytics engineering.
