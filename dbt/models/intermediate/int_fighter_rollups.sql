with fighter_results as (
    select * from {{ ref('stg_fighter_results') }}
),

rollup as (
    select
        fighter_key,
        count(*) as fights,
        sum(case when is_winner then 1 else 0 end) as wins,
        sum(case when is_loser then 1 else 0 end) as losses,
        sum(case when is_finish_win then 1 else 0 end) as finish_wins,
        sum(case when is_ko_win then 1 else 0 end) as ko_wins,
        sum(case when is_submission_win then 1 else 0 end) as submission_wins,
        sum(sig_strikes_landed) as sig_strikes_landed,
        sum(fight_time_minutes) as fight_time_minutes,
        sum(takedowns_landed) as takedowns_landed,
        sum(takedowns_attempted) as takedowns_attempted
    from fighter_results
    where not is_draw_or_nc
    group by fighter_key
)

select
    *,
    wins * 1.0 / nullif(fights, 0) as win_rate,
    finish_wins * 1.0 / nullif(wins, 0) as finish_rate_per_win,
    sig_strikes_landed * 1.0 / nullif(fight_time_minutes, 0) as sig_strikes_per_minute,
    takedowns_landed * 1.0 / nullif(takedowns_attempted, 0) as takedown_accuracy
from rollup
