from __future__ import annotations

import numpy as np
import pandas as pd


def _safe_rate(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    return numerator / denominator.replace(0, np.nan)


def build_fighter_career_metrics(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    mart = tables["mart_fighter_fight_results"].copy()
    fighters = tables["dim_fighters"][["fighter_key", "fighter_name", "country"]]
    events = tables["dim_events"][["event_key", "event_date"]]

    mart = mart.merge(fighters, on="fighter_key", how="left").merge(events, on="event_key", how="left", suffixes=("", "_event"))
    mart["event_date"] = pd.to_datetime(mart["event_date"], errors="coerce")
    mart = mart.sort_values(["fighter_key", "event_date", "fight_id"])
    mart["win"] = mart["is_winner"].astype(int)
    mart["finish_win"] = mart["is_finish_win"].astype(int)
    mart["ko_win"] = mart["is_ko_win"].astype(int)
    mart["submission_win"] = mart["is_submission_win"].astype(int)

    base = (
        mart.groupby(["fighter_key", "fighter_name", "country"], dropna=False)
        .agg(
            fights=("fight_id", "count"),
            wins=("win", "sum"),
            losses=("is_loser", "sum"),
            finish_wins=("finish_win", "sum"),
            ko_wins=("ko_win", "sum"),
            submission_wins=("submission_win", "sum"),
            title_fights=("is_title_fight", "sum"),
            title_wins=("is_winner", lambda values: 0),
            sig_strikes_landed=("sig_strikes_landed", "sum"),
            fight_time_minutes=("fight_time_minutes", "sum"),
            takedowns_landed=("takedowns_landed", "sum"),
            takedowns_attempted=("takedowns_attempted", "sum"),
            last_fight_date=("event_date", "max"),
        )
        .reset_index()
    )

    title_wins = (
        mart[mart["is_title_fight"] & mart["is_winner"]]
        .groupby("fighter_key")
        .size()
        .rename("title_wins_actual")
    )
    base = base.drop(columns=["title_wins"]).merge(title_wins, on="fighter_key", how="left")
    base["title_wins"] = base["title_wins_actual"].fillna(0).astype(int)
    base = base.drop(columns=["title_wins_actual"])

    recent = mart.groupby("fighter_key").tail(3).groupby("fighter_key").agg(recent_wins=("win", "sum")).reset_index()
    base = base.merge(recent, on="fighter_key", how="left")

    base["win_rate"] = _safe_rate(base["wins"], base["fights"])
    base["finish_rate_per_win"] = _safe_rate(base["finish_wins"], base["wins"])
    base["ko_rate_per_win"] = _safe_rate(base["ko_wins"], base["wins"])
    base["submission_rate_per_win"] = _safe_rate(base["submission_wins"], base["wins"])
    base["sig_strikes_per_minute"] = _safe_rate(base["sig_strikes_landed"], base["fight_time_minutes"])
    base["takedown_accuracy"] = _safe_rate(base["takedowns_landed"], base["takedowns_attempted"])
    base["title_fight_success_rate"] = _safe_rate(base["title_wins"], base["title_fights"])
    base["recent_form_index"] = base["recent_wins"].fillna(0) / np.minimum(base["fights"], 3).replace(0, np.nan)

    max_spm = base["sig_strikes_per_minute"].max()
    base["dominance_score"] = (
        0.35 * base["win_rate"].fillna(0)
        + 0.25 * base["finish_rate_per_win"].fillna(0)
        + 0.15 * (base["sig_strikes_per_minute"] / max_spm).fillna(0)
        + 0.10 * base["takedown_accuracy"].fillna(0)
        + 0.10 * base["title_fight_success_rate"].fillna(0)
        + 0.05 * base["recent_form_index"].fillna(0)
    )
    base["career_momentum_score"] = (
        0.55 * base["recent_form_index"].fillna(0)
        + 0.25 * base["win_rate"].fillna(0)
        + 0.20 * base["finish_rate_per_win"].fillna(0)
    )

    return base.sort_values(["dominance_score", "fights"], ascending=[False, False]).reset_index(drop=True)


def build_weight_class_metrics(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    fact = tables["fact_fights"]
    weights = tables["dim_weight_classes"]
    frame = fact.merge(weights, on="weight_class_key", how="left")
    metrics = (
        frame.groupby(["weight_class_key", "weight_class", "gender"], dropna=False)
        .agg(
            fights=("fight_id", "count"),
            title_fights=("is_title_fight", "sum"),
            finish_rate=("is_finish", "mean"),
            knockout_rate=("is_ko", "mean"),
            submission_rate=("is_submission", "mean"),
            decision_rate=("is_decision", "mean"),
            avg_fight_minutes=("elapsed_seconds", lambda values: values.mean() / 60),
            median_fight_minutes=("elapsed_seconds", lambda values: values.median() / 60),
        )
        .reset_index()
    )
    metrics["action_index"] = (
        0.45 * metrics["finish_rate"]
        + 0.25 * metrics["knockout_rate"]
        + 0.20 * metrics["submission_rate"]
        + 0.10 * (1 - metrics["avg_fight_minutes"] / metrics["avg_fight_minutes"].max())
    )
    return metrics.sort_values("action_index", ascending=False).reset_index(drop=True)


def build_event_metrics(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    fact = tables["fact_fights"]
    events = tables["dim_events"]
    locations = tables["dim_locations"]
    frame = fact.merge(events, on="event_key", how="left").merge(locations, on="location_key", how="left")
    metrics = (
        frame.groupby(["event_key", "event_name", "event_date", "event_year", "location_text", "country"], dropna=False)
        .agg(
            fights=("fight_id", "count"),
            finishes=("is_finish", "sum"),
            knockouts=("is_ko", "sum"),
            submissions=("is_submission", "sum"),
            title_fights=("is_title_fight", "sum"),
            avg_fight_minutes=("elapsed_seconds", lambda values: values.mean() / 60),
        )
        .reset_index()
    )
    metrics["finish_rate"] = _safe_rate(metrics["finishes"], metrics["fights"])
    metrics["event_action_score"] = (
        0.50 * metrics["finish_rate"].fillna(0)
        + 0.20 * _safe_rate(metrics["knockouts"], metrics["fights"]).fillna(0)
        + 0.20 * _safe_rate(metrics["submissions"], metrics["fights"]).fillna(0)
        + 0.10 * _safe_rate(metrics["title_fights"], metrics["fights"]).fillna(0)
    )
    return metrics.sort_values(["event_action_score", "finishes"], ascending=[False, False]).reset_index(drop=True)


def build_country_metrics(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    mart = tables["mart_fighter_fight_results"]
    fighters = tables["dim_fighters"][["fighter_key", "country"]]
    frame = mart.merge(fighters, on="fighter_key", how="left")
    metrics = (
        frame.groupby("country", dropna=False)
        .agg(
            fighters=("fighter_key", "nunique"),
            appearances=("fight_id", "count"),
            wins=("is_winner", "sum"),
            finish_wins=("is_finish_win", "sum"),
            title_fight_appearances=("is_title_fight", "sum"),
        )
        .reset_index()
    )
    title_wins = (
        frame[frame["is_title_fight"] & frame["is_winner"]]
        .groupby("country")
        .size()
        .rename("title_fight_wins")
    )
    metrics = metrics.merge(title_wins, on="country", how="left")
    metrics["title_fight_wins"] = metrics["title_fight_wins"].fillna(0).astype(int)
    metrics["win_rate"] = _safe_rate(metrics["wins"], metrics["appearances"])
    metrics["finish_rate_per_win"] = _safe_rate(metrics["finish_wins"], metrics["wins"])
    metrics["title_fight_success_rate"] = _safe_rate(metrics["title_fight_wins"], metrics["title_fight_appearances"])
    return metrics.sort_values(["title_fight_wins", "wins"], ascending=[False, False]).reset_index(drop=True)


def build_historical_trends(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    fact = tables["fact_fights"]
    events = tables["dim_events"]
    frame = fact.merge(events, on="event_key", how="left")
    trends = (
        frame.groupby("event_year", dropna=False)
        .agg(
            events=("event_key", "nunique"),
            fights=("fight_id", "count"),
            title_fights=("is_title_fight", "sum"),
            finish_rate=("is_finish", "mean"),
            knockout_rate=("is_ko", "mean"),
            submission_rate=("is_submission", "mean"),
            decision_rate=("is_decision", "mean"),
            avg_fight_minutes=("elapsed_seconds", lambda values: values.mean() / 60),
        )
        .reset_index()
        .sort_values("event_year")
    )
    trends["finish_rate_3yr_ma"] = trends["finish_rate"].rolling(3, min_periods=1).mean()
    trends["avg_fight_minutes_3yr_ma"] = trends["avg_fight_minutes"].rolling(3, min_periods=1).mean()
    return trends.reset_index(drop=True)


def build_title_defense_metrics(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    fact = tables["fact_fights"]
    events = tables["dim_events"][["event_key", "event_date"]]
    weights = tables["dim_weight_classes"][["weight_class_key", "weight_class"]]
    fighters = tables["dim_fighters"][["fighter_key", "fighter_name"]]
    title_fights = (
        fact[fact["is_title_fight"] & fact["winner_fighter_key"].notna()]
        .merge(events, on="event_key", how="left")
        .merge(weights, on="weight_class_key", how="left")
        .sort_values(["weight_class", "event_date", "fight_id"])
    )
    title_fights["previous_champion_key"] = title_fights.groupby("weight_class")["winner_fighter_key"].shift(1)
    title_fights["is_title_defense"] = title_fights["winner_fighter_key"].eq(title_fights["previous_champion_key"])
    defenses = (
        title_fights.groupby(["winner_fighter_key", "weight_class"], dropna=False)
        .agg(title_defenses=("is_title_defense", "sum"), title_fight_wins=("fight_id", "count"))
        .reset_index()
        .rename(columns={"winner_fighter_key": "fighter_key"})
    )
    return defenses.merge(fighters, on="fighter_key", how="left").sort_values("title_defenses", ascending=False)


def build_advanced_marts(tables: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    return {
        "mart_fighter_career_metrics": build_fighter_career_metrics(tables),
        "mart_weight_class_metrics": build_weight_class_metrics(tables),
        "mart_event_metrics": build_event_metrics(tables),
        "mart_country_metrics": build_country_metrics(tables),
        "mart_historical_trends": build_historical_trends(tables),
        "mart_title_defenses": build_title_defense_metrics(tables),
    }
