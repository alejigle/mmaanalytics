# Data Quality Report

Overall status: **PASS**

## Checks

| Check | Severity | Status | Detail |
|---|---|---:|---|
| fact_fights has unique fight_id | error | PASS | duplicate fight_id rows: 0 |
| fact_fights required foreign keys are not null | error | PASS | required FK nulls checked |
| mart grain is two rows per fight | error | PASS | mart rows: 200, expected: 200 |
| elapsed time does not exceed scheduled time | error | PASS | violations: 0 |
| strikes landed do not exceed attempts | error | PASS | red/blue significant strike pairs checked |
| takedowns landed do not exceed attempts | error | PASS | red/blue takedown pairs checked |
| dimension keys are unique | error | PASS | fighter/event/weight/method/location keys checked |
| event dates parse successfully | error | PASS | event date nulls: 0 |
| country coverage is acceptable | warning | PASS | unknown fighter country rate: 0.0% |

## Highest Missingness

| Table | Column | Missing Rows | Missing Rate |
|---|---|---:|---:|
| mart_active_fighters | recent_win_rate | 9 | 90.0% |
| ml_prefight_features | prior_finish_rate | 125 | 62.5% |
| ml_prefight_features | prior_submission_rate | 125 | 62.5% |
| ml_prefight_features | prior_ko_rate | 125 | 62.5% |
| dim_fighter_status | last_verified_date | 31 | 62.0% |
| mart_fighter_career_metrics | title_fight_success_rate | 30 | 60.0% |
| mart_fighter_current_form | recent_win_rate | 30 | 60.0% |
| mart_fighter_career_metrics | ko_rate_per_win | 25 | 50.0% |
| mart_fighter_career_metrics | finish_rate_per_win | 25 | 50.0% |
| mart_fighter_career_metrics | submission_rate_per_win | 25 | 50.0% |
| mart_country_metrics | title_fight_success_rate | 7 | 43.8% |
| dim_locations | state_region | 2 | 33.3% |
| mart_country_metrics | finish_rate_per_win | 4 | 25.0% |
| ml_prefight_features | prior_sig_strikes_per_minute | 50 | 25.0% |
| ml_prefight_features | prior_win_rate | 50 | 25.0% |
| dim_fighters | nickname | 7 | 14.0% |
| mart_fighter_fight_results | takedown_accuracy | 13 | 6.5% |
| dim_fighter_status | rank_status | 0 | 0.0% |
| dim_fighter_status | is_active | 0 | 0.0% |
| dim_fighter_status | country | 0 | 0.0% |
