-- Feature engineering examples for predictive modeling.
-- Goal: compute only information available before each fight.

WITH fighter_history AS (
    SELECT
        m.fight_id,
        m.event_date,
        m.fighter_key,
        m.opponent_key,
        m.is_winner,
        m.is_finish_win,
        m.is_ko_win,
        m.is_submission_win,
        m.sig_strikes_landed,
        m.fight_time_minutes,
        COUNT(*) OVER (
            PARTITION BY m.fighter_key
            ORDER BY m.event_date, m.fight_id
            ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
        ) AS prior_fights,
        SUM(CASE WHEN m.is_winner THEN 1 ELSE 0 END) OVER (
            PARTITION BY m.fighter_key
            ORDER BY m.event_date, m.fight_id
            ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
        ) AS prior_wins,
        SUM(CASE WHEN m.is_finish_win THEN 1 ELSE 0 END) OVER (
            PARTITION BY m.fighter_key
            ORDER BY m.event_date, m.fight_id
            ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
        ) AS prior_finish_wins,
        SUM(m.sig_strikes_landed) OVER (
            PARTITION BY m.fighter_key
            ORDER BY m.event_date, m.fight_id
            ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
        ) AS prior_sig_strikes_landed,
        SUM(m.fight_time_minutes) OVER (
            PARTITION BY m.fighter_key
            ORDER BY m.event_date, m.fight_id
            ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
        ) AS prior_fight_minutes
    FROM mart_fighter_fight_results m
)
SELECT
    fight_id,
    event_date,
    fighter_key,
    opponent_key,
    is_winner,
    prior_fights,
    prior_wins * 1.0 / NULLIF(prior_fights, 0) AS prior_win_rate,
    prior_finish_wins * 1.0 / NULLIF(prior_wins, 0) AS prior_finish_rate,
    prior_sig_strikes_landed * 1.0 / NULLIF(prior_fight_minutes, 0) AS prior_sig_strikes_per_minute
FROM fighter_history;


-- Paired fight-level feature layout for winner prediction.
WITH red_side AS (
    SELECT
        f.fight_id,
        f.event_key,
        f.red_fighter_key AS fighter_key,
        f.blue_fighter_key AS opponent_key,
        CASE WHEN f.result = 'red_win' THEN 1 ELSE 0 END AS target_red_wins
    FROM fact_fights f
    WHERE f.result IN ('red_win', 'blue_win')
),
fighter_prior AS (
    SELECT
        fighter_key,
        fight_id,
        prior_fights,
        prior_win_rate,
        prior_finish_rate,
        prior_sig_strikes_per_minute
    FROM ml_prefight_features
)
SELECT
    r.fight_id,
    r.event_key,
    r.target_red_wins,
    red.prior_fights AS red_prior_fights,
    blue.prior_fights AS blue_prior_fights,
    red.prior_win_rate - blue.prior_win_rate AS diff_prior_win_rate,
    red.prior_finish_rate - blue.prior_finish_rate AS diff_prior_finish_rate,
    red.prior_sig_strikes_per_minute - blue.prior_sig_strikes_per_minute AS diff_prior_sig_strikes_per_minute
FROM red_side r
LEFT JOIN fighter_prior red ON r.fight_id = red.fight_id AND r.fighter_key = red.fighter_key
LEFT JOIN fighter_prior blue ON r.fight_id = blue.fight_id AND r.opponent_key = blue.fighter_key;
