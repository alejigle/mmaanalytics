# React Frontend

App React + Vite para presentar el proyecto "MMA Analytics Dashboard: UFC Historical Performance Analysis" con una experiencia mas visual y tematizada.

## Como correrla

```powershell
npm install
npm run dev
```

Vite mostrara una URL local, normalmente `http://localhost:5173/`.

## Como actualizar datos

Desde la raiz del repo:

```powershell
python -m src.export_site_data
```

Ese comando genera:

- `site/data.js` para el fallback estatico.
- `frontend/public/data.json` para esta app React.

## Secciones migradas

- Executive overview con KPIs del dataset.
- Active fighter freshness y watchlist.
- Comparador de peleadores activos con fotos ESPN y probabilidades estimadas.
- ESPN current feed y cartelera proxima.
- Filtros analiticos por anio, division, status/metodo y pais.
- Deep stats por division con KO/TKO, sumision y decision.
- EDA con radar, scatter, heatmap y flow chart.
- Metodologia, modelo estrella, Power BI blueprint y case study para entrevistas.

## Build

```powershell
npm run build
```

El build se genera en `frontend/dist/`. Esta carpeta esta ignorada por Git porque es un artefacto reproducible.
