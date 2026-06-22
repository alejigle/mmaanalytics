# 04. Dashboard Power BI

## Objetivo del dashboard

Crear una experiencia ejecutiva y exploratoria que permita analizar la evolucion historica de UFC, identificar peleadores dominantes, comparar divisiones, evaluar eventos y entender patrones geograficos.

## Pagina 1: Executive Overview

Objetivo: dar una vista de alto nivel para stakeholders ejecutivos.

Visuales recomendados:

- KPI cards: total fights, finish rate, KO rate, submission rate, average fight time.
- Time series: fights and events by year.
- Stacked bar: method group by year.
- Treemap: fights by weight class.
- Scatterplot: fighters by win rate vs finish rate, sized by fights.
- Top 10 table: dominant fighters score.

Filtros:

- Year
- Weight class
- Gender
- Country
- Title fight flag

## Pagina 2: Fighter Analysis

Objetivo: comparar peleadores y analizar perfiles competitivos.

Visuales recomendados:

- Fighter selector.
- Radar chart: win rate, finish rate, KO rate, submission rate, sig strikes per minute, takedown accuracy.
- Line chart: performance over time.
- Table: fight history.
- Scatterplot: activity vs dominance.
- Bar chart: wins by method.

Preguntas:

- Que peleadores combinan volumen y eficiencia.
- Quienes finalizan mas en relacion con sus victorias.
- Quienes tienen mejor rendimiento en peleas titulares.

## Pagina 3: Weight Class Analysis

Objetivo: entender estilos y resultados por division.

Visuales recomendados:

- Heatmap: weight class vs method group.
- Boxplot o violin alternativo: fight duration by weight class.
- Bar chart: KO rate and submission rate.
- Time series: division activity by year.
- Matrix: finish rate by gender and weight class.

Preguntas:

- Que peso produce mas nocauts.
- Que peso produce mas sumisiones.
- Donde hay mas decisiones.
- Como cambia la actividad de cada division en el tiempo.

## Pagina 4: Event Analytics

Objetivo: evaluar eventos por volumen, accion y finalizaciones.

Visuales recomendados:

- Ranking table: events by finishes, KOs, submissions.
- Scatterplot: number of fights vs finish rate.
- Stacked bars: method distribution by event.
- Sankey diagram: weight class -> method group -> result.
- KPI cards: fastest finish, average event fight time.

Preguntas:

- Que eventos produjeron mas finalizaciones.
- Que eventos fueron mas orientados a decisiones.
- Que carteleras tuvieron mayor accion por minuto.

## Pagina 5: Geographic Analysis

Objetivo: analizar mercados, sedes y produccion de talento.

Visuales recomendados:

- Geographic map: event locations.
- Choropleth: wins by fighter country.
- Bar chart: countries by title fight wins.
- Matrix: country vs weight class.
- Tooltip page: country profile.

Preguntas:

- Que paises generan mas campeones.
- Donde se celebran mas eventos.
- Que regiones producen mas finalizadores.

## Pagina 6: Historical Trends

Objetivo: contar la evolucion de UFC por epoca.

Visuales recomendados:

- Time series: fights, events and title fights by year.
- Moving average: finish rate over time.
- Area chart: method mix over time.
- Line chart: average fight duration.
- Decomposition tree: changes in finish rate by weight, method and geography.

Preguntas:

- Como ha evolucionado el deporte desde los primeros eventos.
- La UFC se volvio mas tecnica, mas larga o mas orientada a decisiones.
- Que divisiones impulsan cambios en la mezcla de metodos.

## Principios de diseno

- Usar una paleta deportiva sobria: negro, gris, blanco y rojo UFC como acento.
- Mantener KPIs arriba, analisis en el centro y detalle abajo.
- Usar tooltips con definiciones de metricas.
- Evitar paginas saturadas: cada pagina debe responder una familia de preguntas.
- Separar medidas de pelea y medidas de peleador para no mezclar granularidades.
