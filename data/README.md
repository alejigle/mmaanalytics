# Data Zones

Este proyecto separa los datos en zonas para que el pipeline sea auditable.

## raw

Datos extraidos sin transformar. Puede contener HTML de UFCStats o CSV descargados manualmente.

## interim

Datos semilimpios, aun cercanos a la fuente. Sirven para depurar parsing y reglas de calidad.

## processed

Tablas dimensionales listas para consumo analitico y Power BI.

## warehouse

Base local DuckDB con el modelo estrella y vistas analiticas.

## sample

Datos pequenos de ejemplo para ejecutar el pipeline sin depender de internet.
