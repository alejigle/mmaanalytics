# Definiciones de KPIs

## Win Rate

Porcentaje de peleas ganadas por un peleador.

Formula:

`wins / fights`

Usar `mart_fighter_fight_results`.

## Finish Rate

Porcentaje de peleas que terminan por KO/TKO, sumision o descalificacion.

Formula de pelea:

`finished_fights / total_fights`

Formula por peleador:

`finish_wins / wins`

## Knockout Rate

Porcentaje de peleas terminadas por KO/TKO.

Formula:

`ko_fights / total_fights`

## Submission Rate

Porcentaje de peleas terminadas por sumision.

Formula:

`submission_fights / total_fights`

## Average Fight Time

Duracion promedio de pelea.

Formula:

`avg(elapsed_seconds) / 60`

## Title Fight Success Rate

Porcentaje de peleas titulares ganadas por un peleador.

Formula:

`title_fight_wins / title_fight_appearances`

## Significant Strikes per Minute

Volumen ofensivo normalizado por tiempo.

Formula:

`sum(sig_strikes_landed) / sum(fight_time_minutes)`

## Takedown Accuracy

Eficiencia de derribos.

Formula:

`sum(takedowns_landed) / sum(takedowns_attempted)`

## Title Defenses

Cantidad de veces que el campeon retiene el titulo en peleas titulares consecutivas dentro de la misma division.

Logica:

1. Ordenar peleas titulares por division y fecha.
2. Identificar ganador de cada pelea titular.
3. Una defensa ocurre cuando el ganador actual es igual al ganador de la pelea titular anterior de esa division.

Esta metrica se recomienda calcular en SQL con `LAG`.
