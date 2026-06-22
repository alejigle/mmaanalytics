# Portfolio Page

Pagina web estatica para presentar el proyecto "MMA Analytics Dashboard: UFC Historical Performance Analysis".

Incluye:

- KPIs ejecutivos.
- Filtros por anio, peso, metodo y pais del evento.
- Method mix interactivo.
- Tendencia anual filtrable.
- Ranking de peleadores, pesos, eventos y paises.
- Feed ESPN UFC para cartelera actual/proxima.
- Radar chart, scatterplot, heatmap y sankey-style flow sin librerias externas.

## Como verla

Abre `site/index.html` directamente en el navegador.

## Como actualizar los datos visuales

Ejecuta el ETL y luego exporta los datos de la pagina:

```powershell
python -m src.pipeline --source sample
python -m src.export_site_data
```

Si solo quieres regenerar CSVs sin DuckDB:

```powershell
python -m src.pipeline --source sample --skip-load
python -m src.export_site_data
```

La pagina no usa librerias externas, por lo que funciona bien como artefacto local o para GitHub Pages.
