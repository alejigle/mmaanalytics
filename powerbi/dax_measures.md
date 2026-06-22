# DAX Measures

Usa estas medidas como base del semantic model en Power BI.

```DAX
Total Fights =
COUNTROWS ( fact_fights )

Total Events =
DISTINCTCOUNT ( fact_fights[event_key] )

Finish Rate =
DIVIDE (
    CALCULATE ( COUNTROWS ( fact_fights ), fact_fights[is_finish] = TRUE () ),
    [Total Fights]
)

Knockout Rate =
DIVIDE (
    CALCULATE ( COUNTROWS ( fact_fights ), fact_fights[is_ko] = TRUE () ),
    [Total Fights]
)

Submission Rate =
DIVIDE (
    CALCULATE ( COUNTROWS ( fact_fights ), fact_fights[is_submission] = TRUE () ),
    [Total Fights]
)

Average Fight Time Minutes =
DIVIDE ( AVERAGE ( fact_fights[elapsed_seconds] ), 60 )

Fighter Appearances =
COUNTROWS ( mart_fighter_fight_results )

Fighter Wins =
CALCULATE (
    COUNTROWS ( mart_fighter_fight_results ),
    mart_fighter_fight_results[is_winner] = TRUE ()
)

Win Rate =
DIVIDE ( [Fighter Wins], [Fighter Appearances] )

Finish Wins =
CALCULATE (
    COUNTROWS ( mart_fighter_fight_results ),
    mart_fighter_fight_results[is_finish_win] = TRUE ()
)

Finish Rate per Win =
DIVIDE ( [Finish Wins], [Fighter Wins] )

KO Wins =
CALCULATE (
    COUNTROWS ( mart_fighter_fight_results ),
    mart_fighter_fight_results[is_ko_win] = TRUE ()
)

Submission Wins =
CALCULATE (
    COUNTROWS ( mart_fighter_fight_results ),
    mart_fighter_fight_results[is_submission_win] = TRUE ()
)

Significant Strikes per Minute =
DIVIDE (
    SUM ( mart_fighter_fight_results[sig_strikes_landed] ),
    SUM ( mart_fighter_fight_results[fight_time_minutes] )
)

Takedown Accuracy =
DIVIDE (
    SUM ( mart_fighter_fight_results[takedowns_landed] ),
    SUM ( mart_fighter_fight_results[takedowns_attempted] )
)

Title Fight Appearances =
CALCULATE (
    COUNTROWS ( mart_fighter_fight_results ),
    mart_fighter_fight_results[is_title_fight] = TRUE ()
)

Title Fight Wins =
CALCULATE (
    COUNTROWS ( mart_fighter_fight_results ),
    mart_fighter_fight_results[is_title_fight] = TRUE (),
    mart_fighter_fight_results[is_winner] = TRUE ()
)

Title Fight Success Rate =
DIVIDE ( [Title Fight Wins], [Title Fight Appearances] )

Dominance Score =
VAR WinRateWeight = 0.45
VAR FinishWeight = 0.30
VAR StrikeWeight = 0.15
VAR WrestlingWeight = 0.10
RETURN
    WinRateWeight * [Win Rate]
        + FinishWeight * [Finish Rate per Win]
        + StrikeWeight * DIVIDE ( [Significant Strikes per Minute], 8 )
        + WrestlingWeight * [Takedown Accuracy]

Action Index =
0.45 * [Finish Rate]
    + 0.25 * [Knockout Rate]
    + 0.20 * [Submission Rate]
    + 0.10 * ( 1 - DIVIDE ( [Average Fight Time Minutes], 25 ) )

Career Momentum Score =
AVERAGE ( mart_fighter_career_metrics[career_momentum_score] )

Recent Form Index =
AVERAGE ( mart_fighter_career_metrics[recent_form_index] )

Title Defenses =
SUM ( mart_title_defenses[title_defenses] )

Event Action Score =
AVERAGE ( mart_event_metrics[event_action_score] )

Country Title Fight Wins =
SUM ( mart_country_metrics[title_fight_wins] )

Active Fighters =
CALCULATE (
    DISTINCTCOUNT ( dim_fighter_status[fighter_key] ),
    dim_fighter_status[is_active] = TRUE ()
)

Current Relevance Score =
AVERAGE ( mart_active_fighters[current_relevance_score] )

Recent Fights =
COUNTROWS ( mart_recent_fights )

Days Since Latest Event =
MAX ( mart_data_freshness[days_since_latest_event] )

Latest Event Date =
MAX ( mart_data_freshness[latest_event_date] )

Data Freshness Label =
VAR DaysSince = [Days Since Latest Event]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( DaysSince ), "unknown",
        DaysSince <= 7, "fresh",
        DaysSince <= 30, "watch",
        "needs_refresh"
    )

Fights YoY Change =
VAR CurrentYearFights = [Total Fights]
VAR PriorYearFights =
    CALCULATE (
        [Total Fights],
        DATEADD ( dim_events[event_date], -1, YEAR )
    )
RETURN
    DIVIDE ( CurrentYearFights - PriorYearFights, PriorYearFights )

Finish Rate 3Y Moving Average =
AVERAGEX (
    DATESINPERIOD (
        dim_events[event_date],
        MAX ( dim_events[event_date] ),
        -3,
        YEAR
    ),
    [Finish Rate]
)

Average Fight Time 3Y Moving Average =
AVERAGEX (
    DATESINPERIOD (
        dim_events[event_date],
        MAX ( dim_events[event_date] ),
        -3,
        YEAR
    ),
    [Average Fight Time Minutes]
)

KO to Submission Ratio =
DIVIDE ( [Knockout Rate], [Submission Rate] )

Title Fight Share =
DIVIDE ( [Title Fight Appearances], [Fighter Appearances] )

Active Fighter Share =
DIVIDE (
    [Active Fighters],
    DISTINCTCOUNT ( dim_fighters[fighter_key] )
)

Fighter Ranking by Dominance =
RANKX (
    ALLSELECTED ( dim_fighters[fighter_name] ),
    [Dominance Score],
    ,
    DESC,
    Dense
)

Event Ranking by Action =
RANKX (
    ALLSELECTED ( dim_events[event_name] ),
    [Event Action Score],
    ,
    DESC,
    Dense
)
```

## Title Defenses

Para defensas de titulo, se recomienda importarlas desde la vista SQL `vw_title_defenses` o desde una tabla calculada generada en el warehouse. La logica secuencial es mas facil de auditar en SQL que en DAX.
