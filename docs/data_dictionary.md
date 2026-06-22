# Diccionario de datos

## dim_fighters

| Campo | Tipo | Descripcion |
|---|---:|---|
| fighter_key | Integer | Llave surrogate del peleador. |
| fighter_id | String | Identificador natural normalizado. |
| fighter_name | String | Nombre del peleador. |
| nickname | String | Apodo, si esta disponible. |
| country | String | Pais asociado al peleador. |
| stance | String | Guardia o postura principal. |
| height_cm | Integer | Altura en centimetros. |
| reach_cm | Integer | Alcance en centimetros. |
| birth_date | Date | Fecha de nacimiento. |

## dim_events

| Campo | Tipo | Descripcion |
|---|---:|---|
| event_key | Integer | Llave surrogate del evento. |
| event_id | String | Identificador deterministico del evento. |
| event_name | String | Nombre del evento UFC. |
| event_date | Date | Fecha del evento. |
| event_year | Integer | Anio del evento. |
| event_month | Integer | Mes del evento. |
| event_type | String | Tipo de evento: PPV, Fight Night, TV Card, TUF Finale u Other. |

## dim_weight_classes

| Campo | Tipo | Descripcion |
|---|---:|---|
| weight_class_key | Integer | Llave surrogate de la division. |
| weight_class | String | Nombre de la division de peso. |
| gender | String | Men o Women. |
| upper_limit_lbs | Integer | Limite superior oficial aproximado en libras. |
| upper_limit_kg | Decimal | Limite superior aproximado en kilogramos. |

## dim_methods

| Campo | Tipo | Descripcion |
|---|---:|---|
| method_key | Integer | Llave surrogate del metodo. |
| method_id | String | Identificador normalizado del metodo. |
| method | String | Metodo original normalizado. |
| method_group | String | Grupo analitico: KO/TKO, Submission, Decision, Disqualification, No Contest u Other. |
| is_finish_method | Boolean | Indica si el metodo se considera finalizacion. |

## dim_locations

| Campo | Tipo | Descripcion |
|---|---:|---|
| location_key | Integer | Llave surrogate de ubicacion. |
| location_id | String | Identificador deterministico de ubicacion. |
| location_text | String | Ubicacion original normalizada. |
| city | String | Ciudad del evento. |
| state_region | String | Estado, provincia o region. |
| country | String | Pais del evento. |
| latitude | Decimal | Latitud opcional para mapas. |
| longitude | Decimal | Longitud opcional para mapas. |

## fact_fights

| Campo | Tipo | Descripcion |
|---|---:|---|
| fight_id | String | Llave deterministica de la pelea. |
| event_key | Integer | FK a `dim_events`. |
| location_key | Integer | FK a `dim_locations`. |
| weight_class_key | Integer | FK a `dim_weight_classes`. |
| method_key | Integer | FK a `dim_methods`. |
| red_fighter_key | Integer | FK al peleador de esquina roja. |
| blue_fighter_key | Integer | FK al peleador de esquina azul. |
| winner_fighter_key | Integer | FK al ganador, nulo en empate/no contest. |
| loser_fighter_key | Integer | FK al perdedor, nulo en empate/no contest. |
| result | String | red_win, blue_win, draw, no_contest o unknown. |
| is_title_fight | Boolean | Indica si la pelea fue titular. |
| is_finish | Boolean | Indica si termino por finalizacion. |
| is_ko | Boolean | Indica si termino por KO/TKO. |
| is_submission | Boolean | Indica si termino por sumision. |
| is_decision | Boolean | Indica si termino por decision. |
| finish_round | Integer | Round en que termino la pelea. |
| finish_time_seconds | Integer | Segundo dentro del round en que termino. |
| elapsed_seconds | Integer | Duracion total estimada de la pelea. |
| scheduled_rounds | Integer | Rounds programados. |
| scheduled_seconds | Integer | Duracion maxima programada en segundos. |
| total_sig_strikes_landed | Integer | Golpes significativos totales acertados por ambos peleadores. |
| total_sig_strikes_attempted | Integer | Golpes significativos totales intentados por ambos peleadores. |
| total_takedowns_landed | Integer | Derribos totales acertados por ambos peleadores. |
| total_takedowns_attempted | Integer | Derribos totales intentados por ambos peleadores. |

## mart_fighter_fight_results

| Campo | Tipo | Descripcion |
|---|---:|---|
| fight_id | String | FK a `fact_fights`. |
| event_key | Integer | FK a `dim_events`. |
| event_date | Date | Fecha del evento para analisis temporal. |
| fighter_key | Integer | Peleador analizado. |
| opponent_key | Integer | Oponente en esa pelea. |
| weight_class_key | Integer | Division de peso. |
| method_key | Integer | Metodo de la pelea. |
| corner | String | Red o blue. |
| is_winner | Boolean | Indica si el peleador gano. |
| is_loser | Boolean | Indica si el peleador perdio. |
| is_draw_or_nc | Boolean | Indica empate o no contest. |
| is_title_fight | Boolean | Indica pelea titular. |
| is_finish_win | Boolean | Indica victoria por finalizacion. |
| is_ko_win | Boolean | Indica victoria por KO/TKO. |
| is_submission_win | Boolean | Indica victoria por sumision. |
| is_decision_win | Boolean | Indica victoria por decision. |
| sig_strikes_landed | Integer | Golpes significativos acertados por el peleador. |
| sig_strikes_attempted | Integer | Golpes significativos intentados por el peleador. |
| takedowns_landed | Integer | Derribos acertados por el peleador. |
| takedowns_attempted | Integer | Derribos intentados por el peleador. |
| control_seconds | Integer | Tiempo de control en segundos. |
| fight_time_minutes | Decimal | Duracion de la pelea en minutos. |
| sig_strikes_per_minute | Decimal | Golpes significativos por minuto. |
| takedown_accuracy | Decimal | Derribos acertados / intentados. |

## mart_fighter_career_metrics

| Campo | Tipo | Descripcion |
|---|---:|---|
| fighter_key | Integer | Llave del peleador. |
| fighter_name | String | Nombre del peleador. |
| country | String | Pais del peleador. |
| fights | Integer | Peleas registradas. |
| wins | Integer | Victorias. |
| losses | Integer | Derrotas. |
| finish_wins | Integer | Victorias por finalizacion. |
| title_fights | Integer | Apariciones en peleas titulares. |
| title_wins | Integer | Victorias en peleas titulares. |
| win_rate | Decimal | Victorias / peleas. |
| finish_rate_per_win | Decimal | Finalizaciones / victorias. |
| sig_strikes_per_minute | Decimal | Golpes significativos por minuto. |
| takedown_accuracy | Decimal | Derribos acertados / intentados. |
| title_fight_success_rate | Decimal | Victorias titulares / apariciones titulares. |
| recent_form_index | Decimal | Victorias en ultimas tres peleas / peleas recientes. |
| dominance_score | Decimal | Score compuesto de dominio. |
| career_momentum_score | Decimal | Score compuesto de forma reciente y carrera. |

## mart_weight_class_metrics

| Campo | Tipo | Descripcion |
|---|---:|---|
| weight_class_key | Integer | Llave de division. |
| weight_class | String | Division de peso. |
| gender | String | Men o Women. |
| fights | Integer | Total de peleas. |
| title_fights | Integer | Peleas titulares. |
| finish_rate | Decimal | Peleas finalizadas / peleas. |
| knockout_rate | Decimal | KOs / peleas. |
| submission_rate | Decimal | Sumisiones / peleas. |
| decision_rate | Decimal | Decisiones / peleas. |
| avg_fight_minutes | Decimal | Duracion promedio. |
| action_index | Decimal | Score compuesto de accion. |

## mart_event_metrics

| Campo | Tipo | Descripcion |
|---|---:|---|
| event_key | Integer | Llave del evento. |
| event_name | String | Nombre del evento. |
| event_date | Date | Fecha del evento. |
| location_text | String | Ubicacion del evento. |
| country | String | Pais del evento. |
| fights | Integer | Peleas en el evento. |
| finishes | Integer | Finalizaciones. |
| knockouts | Integer | KOs/TKOs. |
| submissions | Integer | Sumisiones. |
| event_action_score | Decimal | Score de accion del evento. |

## mart_country_metrics

| Campo | Tipo | Descripcion |
|---|---:|---|
| country | String | Pais del peleador. |
| fighters | Integer | Peleadores distintos. |
| appearances | Integer | Apariciones totales. |
| wins | Integer | Victorias. |
| finish_wins | Integer | Victorias por finalizacion. |
| title_fight_appearances | Integer | Apariciones titulares. |
| title_fight_wins | Integer | Victorias titulares. |
| win_rate | Decimal | Victorias / apariciones. |
| title_fight_success_rate | Decimal | Victorias titulares / apariciones titulares. |

## mart_historical_trends

| Campo | Tipo | Descripcion |
|---|---:|---|
| event_year | Integer | Anio del evento. |
| events | Integer | Eventos distintos. |
| fights | Integer | Peleas. |
| title_fights | Integer | Peleas titulares. |
| finish_rate | Decimal | Tasa de finalizacion anual. |
| knockout_rate | Decimal | Tasa de KO anual. |
| submission_rate | Decimal | Tasa de sumision anual. |
| avg_fight_minutes | Decimal | Duracion promedio anual. |
| finish_rate_3yr_ma | Decimal | Media movil de 3 anios de finish rate. |
| avg_fight_minutes_3yr_ma | Decimal | Media movil de 3 anios de duracion. |

## dim_fighter_status

| Campo | Tipo | Descripcion |
|---|---:|---|
| fighter_key | Integer | Llave del peleador. |
| fighter_id | String | Identificador normalizado. |
| fighter_name | String | Nombre del peleador. |
| country | String | Pais del peleador. |
| is_active | Boolean | Indica si el peleador esta activo segun enrichment. |
| roster_status | String | Estado del roster: Active, Retired, Former UFC, Unknown. |
| primary_weight_class | String | Division actual o principal. |
| rank_status | String | Contexto actual: champion, contender, veteran, etc. |
| last_verified_date | Date | Fecha de verificacion del enrichment. |
| source | String | Fuente o metodo del enrichment. |

## mart_active_fighters

| Campo | Tipo | Descripcion |
|---|---:|---|
| fighter_key | Integer | Llave del peleador activo. |
| fighter_name | String | Nombre del peleador. |
| country | String | Pais del peleador. |
| fights | Integer | Peleas historicas registradas. |
| wins | Integer | Victorias historicas. |
| win_rate | Decimal | Win rate historico. |
| dominance_score | Decimal | Score historico de dominio. |
| career_momentum_score | Decimal | Score de momentum de carrera. |
| roster_status | String | Estado actual del roster. |
| primary_weight_class | String | Division actual o principal. |
| rank_status | String | Contexto actual. |
| last_fight_date | Date | Ultima pelea registrada. |
| days_since_last_fight | Integer | Dias desde la ultima pelea registrada. |
| fights_last_730_days | Integer | Peleas en ventana reciente. |
| recent_win_rate | Decimal | Win rate reciente. |
| current_relevance_score | Decimal | Score combinado de actividad, forma y frescura. |

## mart_recent_fights

| Campo | Tipo | Descripcion |
|---|---:|---|
| fight_id | String | Llave de pelea. |
| event_name | String | Evento. |
| event_date | Date | Fecha del evento. |
| weight_class | String | Division. |
| method_group | String | Grupo de metodo. |
| winner_name | String | Ganador. |
| is_title_fight | Boolean | Pelea titular. |
| is_finish | Boolean | Finalizacion. |
| days_before_latest_event | Integer | Dias antes del ultimo evento en el dataset. |

## mart_data_freshness

| Campo | Tipo | Descripcion |
|---|---:|---|
| dataset | String | Nombre del dataset. |
| source | String | Fuente usada para el pipeline. |
| latest_event_date | Date | Fecha del evento mas reciente. |
| latest_event_name | String | Nombre del evento mas reciente. |
| days_since_latest_event | Integer | Dias entre la corrida y el ultimo evento. |
| pipeline_run_date | Date | Fecha de corrida del pipeline. |
| freshness_status | String | fresh o needs_refresh. |
| recommended_refresh | String | Comando recomendado para refrescar datos. |
