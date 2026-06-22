from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .config import PATHS
from .transform import slugify


ACTIVE_ROSTER_PATH = PATHS.enrichment / "active_fighters.csv"


def load_active_roster(path: Path = ACTIVE_ROSTER_PATH) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame(
            columns=[
                "fighter_name",
                "is_active",
                "roster_status",
                "primary_weight_class",
                "rank_status",
                "last_verified_date",
                "source",
            ]
        )
    roster = pd.read_csv(path)
    roster["fighter_id"] = roster["fighter_name"].map(slugify)
    roster["is_active"] = roster["is_active"].astype(str).str.lower().isin(["true", "1", "yes", "active"])
    roster["last_verified_date"] = pd.to_datetime(roster["last_verified_date"], errors="coerce")
    return roster


def build_dim_fighter_status(tables: dict[str, pd.DataFrame], roster: pd.DataFrame) -> pd.DataFrame:
    fighters = tables["dim_fighters"][["fighter_key", "fighter_id", "fighter_name", "country"]].copy()
    status = fighters.merge(
        roster[
            [
                "fighter_id",
                "is_active",
                "roster_status",
                "primary_weight_class",
                "rank_status",
                "last_verified_date",
                "source",
            ]
        ],
        on="fighter_id",
        how="left",
    )
    status["is_active"] = status["is_active"].fillna(False).astype(bool)
    status["roster_status"] = status["roster_status"].fillna("Unknown")
    status["primary_weight_class"] = status["primary_weight_class"].fillna("Unknown")
    status["rank_status"] = status["rank_status"].fillna("Unranked/Unknown")
    status["source"] = status["source"].fillna("not_enriched")
    return status.sort_values(["is_active", "fighter_name"], ascending=[False, True]).reset_index(drop=True)


def _fight_frame(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    fact = tables["fact_fights"]
    events = tables["dim_events"][["event_key", "event_name", "event_date", "event_year"]]
    weights = tables["dim_weight_classes"][["weight_class_key", "weight_class"]]
    methods = tables["dim_methods"][["method_key", "method_group", "method"]]
    fighters = tables["dim_fighters"][["fighter_key", "fighter_name"]]
    frame = fact.merge(events, on="event_key", how="left").merge(weights, on="weight_class_key", how="left").merge(methods, on="method_key", how="left")
    frame = frame.merge(
        fighters.rename(columns={"fighter_key": "winner_fighter_key", "fighter_name": "winner_name"}),
        on="winner_fighter_key",
        how="left",
    )
    return frame


def build_recent_fights(tables: dict[str, pd.DataFrame], recent_days: int = 730) -> pd.DataFrame:
    frame = _fight_frame(tables)
    frame["event_date"] = pd.to_datetime(frame["event_date"], errors="coerce")
    max_event_date = frame["event_date"].max()
    if pd.isna(max_event_date):
        return frame.head(0)
    cutoff = max_event_date - pd.Timedelta(days=recent_days)
    recent = frame[frame["event_date"].ge(cutoff)].copy()
    recent["days_before_latest_event"] = (max_event_date - recent["event_date"]).dt.days
    columns = [
        "fight_id",
        "event_name",
        "event_date",
        "event_year",
        "weight_class",
        "method_group",
        "winner_name",
        "is_title_fight",
        "is_finish",
        "elapsed_seconds",
        "days_before_latest_event",
    ]
    return recent[columns].sort_values(["event_date", "fight_id"], ascending=[False, True]).reset_index(drop=True)


def build_fighter_current_form(tables: dict[str, pd.DataFrame], status: pd.DataFrame, recent_days: int = 730) -> pd.DataFrame:
    mart = tables["mart_fighter_fight_results"].copy()
    fighters = tables["dim_fighters"][["fighter_key", "fighter_name", "country"]]
    events = tables["dim_events"][["event_key", "event_date"]]
    mart = mart.merge(fighters, on="fighter_key", how="left").merge(events, on="event_key", how="left", suffixes=("", "_event"))
    mart["event_date"] = pd.to_datetime(mart["event_date"], errors="coerce")
    max_event_date = mart["event_date"].max()
    cutoff = max_event_date - pd.Timedelta(days=recent_days) if pd.notna(max_event_date) else pd.Timestamp.min
    mart["is_recent"] = mart["event_date"].ge(cutoff)
    mart["win"] = mart["is_winner"].astype(int)
    mart["finish_win"] = mart["is_finish_win"].astype(int)

    last_three = (
        mart.sort_values(["fighter_key", "event_date", "fight_id"])
        .groupby("fighter_key", group_keys=False)
        .tail(3)
        .groupby("fighter_key")
        .agg(last_3_fights=("fight_id", "count"), last_3_wins=("win", "sum"), last_3_finish_wins=("finish_win", "sum"))
        .reset_index()
    )
    recent = (
        mart[mart["is_recent"]]
        .groupby("fighter_key")
        .agg(fights_last_730_days=("fight_id", "count"), wins_last_730_days=("win", "sum"), finishes_last_730_days=("finish_win", "sum"))
        .reset_index()
    )
    last_fight = mart.groupby("fighter_key").agg(last_fight_date=("event_date", "max")).reset_index()

    form = fighters.merge(last_three, on="fighter_key", how="left").merge(recent, on="fighter_key", how="left").merge(last_fight, on="fighter_key", how="left")
    form = form.merge(status[["fighter_key", "is_active", "roster_status", "primary_weight_class", "rank_status"]], on="fighter_key", how="left")
    for column in ["last_3_fights", "last_3_wins", "last_3_finish_wins", "fights_last_730_days", "wins_last_730_days", "finishes_last_730_days"]:
        form[column] = form[column].fillna(0).astype(int)
    form["days_since_last_fight"] = (max_event_date - form["last_fight_date"]).dt.days if pd.notna(max_event_date) else np.nan
    form["recent_win_rate"] = form["wins_last_730_days"] / form["fights_last_730_days"].replace(0, np.nan)
    form["last_3_win_rate"] = form["last_3_wins"] / form["last_3_fights"].replace(0, np.nan)
    form["current_relevance_score"] = (
        0.45 * form["is_active"].fillna(False).astype(int)
        + 0.25 * form["recent_win_rate"].fillna(0)
        + 0.20 * form["last_3_win_rate"].fillna(0)
        + 0.10 * (1 - (form["days_since_last_fight"].fillna(9999).clip(0, 1460) / 1460))
    )
    return form.sort_values(["current_relevance_score", "last_fight_date"], ascending=[False, False]).reset_index(drop=True)


def build_active_fighters(tables: dict[str, pd.DataFrame], status: pd.DataFrame, current_form: pd.DataFrame) -> pd.DataFrame:
    career = tables.get("mart_fighter_career_metrics")
    if career is None:
        career = tables["dim_fighters"][["fighter_key", "fighter_name", "country"]].copy()
    columns = [
        "fighter_key",
        "fighter_name",
        "country",
        "fights",
        "wins",
        "win_rate",
        "dominance_score",
        "career_momentum_score",
    ]
    available_columns = [column for column in columns if column in career.columns]
    active = career[available_columns].merge(
        status[["fighter_key", "is_active", "roster_status", "primary_weight_class", "rank_status"]],
        on="fighter_key",
        how="left",
    )
    active = active.merge(
        current_form[["fighter_key", "last_fight_date", "days_since_last_fight", "fights_last_730_days", "recent_win_rate", "current_relevance_score"]],
        on="fighter_key",
        how="left",
    )
    return active[active["is_active"].fillna(False)].sort_values("current_relevance_score", ascending=False).reset_index(drop=True)


def build_data_freshness(tables: dict[str, pd.DataFrame], source: str = "processed") -> pd.DataFrame:
    events = tables["dim_events"].copy()
    events["event_date"] = pd.to_datetime(events["event_date"], errors="coerce")
    max_event_date = events["event_date"].max()
    today = pd.Timestamp.utcnow().normalize().tz_localize(None)
    latest = events.sort_values("event_date", ascending=False).head(1)
    latest_event_name = latest["event_name"].iloc[0] if not latest.empty else "Unknown"
    days_since = int((today - max_event_date).days) if pd.notna(max_event_date) else None
    return pd.DataFrame(
        [
            {
                "dataset": "ufc_analytics",
                "source": source,
                "latest_event_date": max_event_date.date().isoformat() if pd.notna(max_event_date) else None,
                "latest_event_name": latest_event_name,
                "days_since_latest_event": days_since,
                "pipeline_run_date": today.date().isoformat(),
                "freshness_status": "fresh" if days_since is not None and days_since <= 30 else "needs_refresh",
                "recommended_refresh": "Run python -m src.pipeline --source ufcstats --limit-events 25 after each UFC event.",
            }
        ]
    )


def build_current_context_marts(tables: dict[str, pd.DataFrame], source: str = "processed") -> dict[str, pd.DataFrame]:
    roster = load_active_roster()
    status = build_dim_fighter_status(tables, roster)
    recent_fights = build_recent_fights(tables)
    current_form = build_fighter_current_form(tables, status)
    active_fighters = build_active_fighters(tables, status, current_form)
    freshness = build_data_freshness(tables, source=source)
    return {
        "dim_fighter_status": status,
        "mart_recent_fights": recent_fights,
        "mart_fighter_current_form": current_form,
        "mart_active_fighters": active_fighters,
        "mart_data_freshness": freshness,
    }
