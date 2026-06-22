# Talking points para entrevistas

## Historia corta del proyecto

"Construí una solucion analitica end-to-end para peleas historicas de UFC. Tome datos raw de eventos y peleas, los limpie con Python, los modele en un esquema estrella, cree KPIs de rendimiento deportivo, escribi SQL avanzado para analisis historico y diseñe un dashboard Power BI con paginas ejecutivas y exploratorias. Tambien deje preparado un dataset opcional para modelos predictivos."

## Habilidades demostradas

### Definicion de problema de negocio

Demuestra que no solo produces graficas, sino que conectas datos con decisiones: scouting, expansion, programacion de eventos y analisis de rendimiento.

Preguntas posibles:

- Quien es el usuario final del dashboard.
- Que decision se puede tomar con cada pagina.
- Como priorizaste las metricas.

### Arquitectura

Demuestra pensamiento end-to-end: fuente, raw zone, transformacion, warehouse, semantic layer y dashboard.

Preguntas posibles:

- Por que separar raw, processed y warehouse.
- Como manejarias cambios en la fuente.
- Como migrarias de DuckDB a PostgreSQL o BigQuery.

### ETL Python

Demuestra limpieza, estandarizacion, parsing, metric engineering y reproducibilidad.

Preguntas posibles:

- Como manejas valores faltantes.
- Como garantizas que los ids sean estables.
- Como evitarias duplicados si corres el pipeline varias veces.

### Modelo dimensional

Demuestra capacidad de diseñar para BI, no solo para almacenamiento transaccional.

Preguntas posibles:

- Por que usar esquema estrella.
- Cual es la granularidad de la tabla de hechos.
- Por que crear un mart por peleador.
- Como resolver relaciones multiples a la dimension Fighters.

### SQL avanzado

Demuestra manejo de CTEs, window functions, rankings, moving averages, percentiles y logica historica.

Preguntas posibles:

- Como calcularias title defenses con window functions.
- Como rankearias peleadores evitando sesgo por poco volumen.
- Como calculas moving average anual de finish rate.

### Power BI

Demuestra modelado semantico, DAX, storytelling visual y experiencia de usuario.

Preguntas posibles:

- Que medidas van en DAX y cuales en ETL.
- Como evitarias doble conteo al analizar peleadores.
- Como diseñarias drill-through de peleador a historial de peleas.

### Machine Learning

Demuestra criterio predictivo, feature engineering y control de leakage.

Preguntas posibles:

- Por que usarias split temporal.
- Que variables pueden causar leakage.
- Como interpretarias feature importance.

### Datos actuales y frescura

Demuestra que sabes separar historia inmutable de contexto operativo actual.

Preguntas posibles:

- Como identificas peleadores activos vs retirados.
- Como sabes si el dataset esta fresco.
- Como actualizarias eventos recientes sin reconstruir todo manualmente.
- Por que active roster debe ser enrichment y no inferirse solamente de peleas historicas.

## Metricas para destacar

- Finish Rate: muestra entendimiento del producto deportivo y entretenimiento.
- Title Fight Success Rate: mide rendimiento bajo alta presion.
- Significant Strikes per Minute: normaliza volumen por tiempo.
- Takedown Accuracy: muestra eficiencia tecnica, no solo volumen.
- Title Defenses: requiere logica historica secuencial, buena pregunta para SQL.

## Respuesta fuerte ante "que harias despues"

- Automatizar scraping incremental por evento nuevo.
- Agregar odds historicas para comparar performance real vs expectativa de mercado.
- Enriquecer nacionalidades, gimnasios y rankings oficiales.
- Publicar el dashboard en Power BI Service con refresh programado.
- Agregar tests de calidad con Great Expectations o dbt tests.
