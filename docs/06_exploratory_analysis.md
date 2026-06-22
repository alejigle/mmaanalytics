# 06. Analisis exploratorio

Este documento define el enfoque de EDA que se debe ejecutar antes de publicar el dashboard.

## 1. Quienes son los peleadores mas dominantes

Metricas:

- Fights
- Wins
- Win Rate
- Finish Rate per Win
- Significant Strikes per Minute
- Takedown Accuracy
- Title Fight Success Rate

Regla recomendada:

- Filtrar peleadores con minimo 5 peleas para reducir sesgo por muestras pequenas.
- Crear un `Dominance Score` ponderado.
- Mostrar ranking y tambien componentes del score.

SQL recomendado:

- Ver consulta 1 en `sql/02_advanced_analytics.sql`.

Visual:

- Scatterplot: Win Rate vs Finish Rate per Win, tamano por Fights, color por Weight Class.

## 2. Que peso produce mas nocauts

Metricas:

- KO fights
- Total fights
- Knockout Rate
- Finish Rate
- Submission Rate

Regla recomendada:

- Comparar tasas, no solo conteos absolutos.
- Mostrar tambien numero de peleas para contexto.

Visual:

- Heatmap: Weight Class x Method Group.
- Bar chart ordenado por Knockout Rate.

## 3. Que paises generan mas campeones

Metricas:

- Title Fight Appearances
- Title Fight Wins
- Title Fight Success Rate
- Distinct Title Fighters

Regla recomendada:

- Usar pais del peleador, no pais del evento.
- Separar campeones oficiales de ganadores de pelea titular si se hace enrichment manual.
- En este proyecto base, "campeones" se aproxima como ganadores de peleas titulares.

Visual:

- Choropleth por pais.
- Bar chart de Top Countries by Title Fight Wins.

## 4. Que eventos producen mas finalizaciones

Metricas:

- Fights
- Finishes
- Finish Rate
- Knockouts
- Submissions
- Average Fight Time

Regla recomendada:

- Rankear por finalizaciones y usar finish rate como desempate.
- Mostrar eventos con pocos combates con una nota de volumen.

Visual:

- Ranking table con conditional formatting.
- Scatterplot: Total Fights vs Finish Rate.

## 5. Como ha evolucionado la UFC con los anios

Metricas:

- Events by Year
- Fights by Year
- Finish Rate by Year
- KO Rate by Year
- Submission Rate by Year
- Average Fight Time by Year
- Title Fights by Year

Regla recomendada:

- Usar moving averages de 3 anios para reducir ruido.
- Separar eventos antiguos si las reglas historicas generan outliers.

Visual:

- Time series con lineas de tendencia.
- Area chart de mezcla de metodos.

## 6. Checks iniciales de calidad

Antes del dashboard:

- Revisar duplicados por `fight_id`.
- Confirmar que cada pelea tenga dos peleadores.
- Verificar que los golpes acertados no superen intentados.
- Revisar outliers de duracion.
- Confirmar que los resultados nulos sean Draw, No Contest o Unknown.
- Medir porcentaje de nulos por columna.

## 7. Narrativa ejecutiva esperada

El dashboard debe permitir contar una historia:

1. La UFC crecio en volumen de eventos y peleas.
2. Las divisiones no tienen el mismo perfil de finalizacion.
3. Algunos peleadores destacan por consistencia, otros por finalizacion.
4. La geografia importa para entender talento y expansion.
5. Las peleas titulares permiten medir rendimiento en escenarios de alta presion.
