with fighter_rollups as (
    select * from {{ ref('int_fighter_rollups') }}
),

fighters as (
    select fighter_key, fighter_name, country from dim_fighters
),

scored as (
    select
        f.fighter_name,
        f.country,
        r.*,
        0.45 * coalesce(r.win_rate, 0)
            + 0.30 * coalesce(r.finish_rate_per_win, 0)
            + 0.15 * coalesce(r.sig_strikes_per_minute / nullif(max(r.sig_strikes_per_minute) over (), 0), 0)
            + 0.10 * coalesce(r.takedown_accuracy, 0)
            as dominance_score
    from fighter_rollups r
    join fighters f on r.fighter_key = f.fighter_key
)

select * from scored
