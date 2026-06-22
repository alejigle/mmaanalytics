# 02. Arquitectura del proyecto

## Vista general

```mermaid
flowchart TB
    subgraph Sources["Fuentes de datos"]
        A1["UFCStats: eventos, peleas, estadisticas"]
        A2["CSV historico descargado"]
        A3["Kaggle como acelerador de prototipo"]
    end

    subgraph ETL["Python ETL"]
        B1["Extract: descarga o lectura CSV"]
        B2["Clean: tipos, nulos, nombres, fechas"]
        B3["Standardize: metodos, pesos, paises"]
        B4["Derive: KPIs y flags"]
        B5["Validate: checks de calidad"]
    end

    subgraph Warehouse["Data Warehouse"]
        C1["dim_fighters"]
        C2["dim_events"]
        C3["dim_weight_classes"]
        C4["dim_methods"]
        C5["dim_locations"]
        C6["fact_fights"]
        C7["mart_fighter_fight_results"]
    end

    subgraph BI["Consumo analitico"]
        D1["SQL avanzado"]
        D2["Power BI semantic model"]
        D3["Dashboard"]
        D4["ML dataset opcional"]
    end

    Sources --> ETL --> Warehouse --> BI
```

## Fuente de datos

Fuente primaria recomendada: UFCStats, porque contiene paginas oficiales por evento, pelea y peleador.

Fuentes alternativas:

- CSV descargado desde Kaggle para construir el prototipo rapidamente.
- Datos enriquecidos manualmente para campeones, nacionalidad o geolocalizacion si la fuente principal no lo incluye.

## Proceso ETL

### Extract

- Descarga HTML de UFCStats o lee CSV local.
- Guarda una copia raw para trazabilidad.
- Evita transformar durante la extraccion.

### Transform

- Normaliza nombres de peleadores, eventos, pesos y metodos.
- Convierte fechas y duracion de pelea.
- Separa ciudad, region y pais.
- Resuelve valores faltantes.
- Crea surrogate keys para dimensiones.
- Calcula flags: title fight, finish, KO, submission, decision.
- Calcula metricas derivadas: fight time, strikes per minute, takedown accuracy.

### Load

- Carga tablas procesadas a DuckDB para desarrollo local.
- Exporta CSVs listos para Power BI.
- Mantiene SQL DDL para migrar a PostgreSQL, SQL Server o BigQuery si se desea.

## Data Warehouse

El warehouse usa un modelo estrella porque:

- Simplifica el consumo en Power BI.
- Reduce ambiguedad en medidas DAX.
- Facilita filtros por dimension.
- Permite performance razonable incluso con muchos anios de datos.

Tabla central:

- `fact_fights`: una fila por pelea.

Dimensiones:

- `dim_fighters`
- `dim_events`
- `dim_weight_classes`
- `dim_methods`
- `dim_locations`

Mart adicional:

- `mart_fighter_fight_results`: una fila por peleador por pelea. Facilita win rate, actividad, rachas y rankings por peleador.

## Dashboard final

Power BI consume las tablas procesadas o las vistas del warehouse. El modelo semantico contiene medidas DAX para KPIs ejecutivos y paginas especializadas por peleador, peso, evento, geografia y tendencias.

## Calidad de datos

Checks minimos:

- No duplicar `fight_id`.
- Toda pelea debe tener evento, peso y metodo.
- `elapsed_seconds` no puede superar `scheduled_seconds` salvo overtime historico documentado.
- Si hay ganador, debe coincidir con rojo o azul.
- Intentos de golpes y derribos no pueden ser menores que los acertados.
- Fechas futuras se marcan para revision.

## Riesgos y mitigaciones

- Cambios en HTML de la fuente: guardar raw HTML y aislar parsing.
- Nacionalidades faltantes: usar tabla de enrichment separada.
- Peleas antiguas con reglas distintas: documentar epoca y scheduled rounds.
- Ambiguedad en peleas titulares: derivar defensas desde secuencia historica y validar manualmente campeones oficiales si se requiere precision absoluta.
