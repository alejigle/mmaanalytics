# 03. Modelo de datos

## Enfoque

El proyecto utiliza esquema estrella. La granularidad de `fact_fights` es una pelea UFC. Para analisis por peleador, se crea el mart `mart_fighter_fight_results` con dos filas por pelea, una por cada competidor.

## Diagrama entidad-relacion

```mermaid
erDiagram
    dim_fighters ||--o{ fact_fights : "red_fighter_key"
    dim_fighters ||--o{ fact_fights : "blue_fighter_key"
    dim_fighters ||--o{ fact_fights : "winner_fighter_key"
    dim_fighters ||--o{ fact_fights : "loser_fighter_key"
    dim_events ||--o{ fact_fights : "event_key"
    dim_weight_classes ||--o{ fact_fights : "weight_class_key"
    dim_methods ||--o{ fact_fights : "method_key"
    dim_locations ||--o{ fact_fights : "location_key"
    fact_fights ||--o{ mart_fighter_fight_results : "fight_id"
    dim_fighters ||--o{ mart_fighter_fight_results : "fighter_key"

    dim_fighters {
        int fighter_key PK
        string fighter_id
        string fighter_name
        string nickname
        string stance
        int height_cm
        int reach_cm
        date birth_date
        string country
    }

    dim_events {
        int event_key PK
        string event_id
        string event_name
        date event_date
        int event_year
        int event_month
        string event_type
    }

    dim_weight_classes {
        int weight_class_key PK
        string weight_class
        string gender
        int upper_limit_lbs
        decimal upper_limit_kg
    }

    dim_methods {
        int method_key PK
        string method
        string method_group
        boolean is_finish_method
    }

    dim_locations {
        int location_key PK
        string location_text
        string city
        string state_region
        string country
        decimal latitude
        decimal longitude
    }

    fact_fights {
        string fight_id PK
        int event_key FK
        int location_key FK
        int weight_class_key FK
        int method_key FK
        int red_fighter_key FK
        int blue_fighter_key FK
        int winner_fighter_key FK
        int loser_fighter_key FK
        string result
        boolean is_title_fight
        boolean is_finish
        boolean is_ko
        boolean is_submission
        boolean is_decision
        int finish_round
        int finish_time_seconds
        int elapsed_seconds
        int scheduled_rounds
        int scheduled_seconds
        int total_sig_strikes_landed
        int total_sig_strikes_attempted
        int total_takedowns_landed
        int total_takedowns_attempted
    }
```

## Granularidad

### fact_fights

Una fila representa una pelea. Esta tabla se usa para:

- Conteo de peleas.
- Distribucion de metodos.
- Duracion promedio.
- Analisis por peso, evento, tiempo y ubicacion.
- Exito en peleas titulares.

### mart_fighter_fight_results

Una fila representa la participacion de un peleador en una pelea. Esta tabla se usa para:

- Win rate por peleador.
- Finish rate ofensivo.
- Strikes per minute por peleador.
- Takedown accuracy.
- Rankings y rachas.
- Features para machine learning.

## Llaves

- Llaves tecnicas: enteros secuenciales en dimensiones.
- Llaves naturales: slugs estables como `fighter_id`, `event_id` y `fight_id`.
- `fight_id` se genera con hash deterministico de evento, fecha, peleadores y division.

## Reglas de modelado

- Una pelea puede tener resultado sin ganador, por ejemplo empate o no contest.
- Para empates, `winner_fighter_key` y `loser_fighter_key` quedan nulos.
- Las dimensiones usan miembro `Unknown` cuando la fuente no trae un valor confiable.
- Peleas titulares se modelan con `is_title_fight`; defensas se calculan secuencialmente en SQL.
- Nacionalidad y geolocalizacion se tratan como atributos enriquecibles.
