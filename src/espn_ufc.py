from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd
import requests

from .config import PATHS


ESPN_UFC_SCOREBOARD_URL = "https://site.api.espn.com/apis/site/v2/sports/mma/ufc/scoreboard"
CURRENT_DIR = PATHS.data / "current"
RAW_ESPN_PATH = PATHS.raw / "espn_ufc_scoreboard.json"


def fetch_espn_scoreboard(url: str = ESPN_UFC_SCOREBOARD_URL, dates: str | None = None, timeout: int = 30) -> dict[str, Any]:
    params = {"dates": dates} if dates else None
    response = requests.get(url, params=params, timeout=timeout, headers={"User-Agent": "mma-analytics-dashboard/1.0"})
    response.raise_for_status()
    payload = response.json()
    payload["_query_dates"] = dates or "default"
    return payload


def fetch_espn_scoreboards(url: str = ESPN_UFC_SCOREBOARD_URL, dates: list[str] | None = None) -> list[dict[str, Any]]:
    date_values = dates or ["default"]
    return [fetch_espn_scoreboard(url=url, dates=None if value == "default" else value) for value in date_values]


def _record_summary(competitor: dict[str, Any]) -> str:
    for record in competitor.get("records", []):
        if record.get("name") == "overall" or record.get("type") == "total":
            return record.get("summary", "")
    return ""


def _country_name(competitor: dict[str, Any]) -> str:
    athlete = competitor.get("athlete", {})
    flag = athlete.get("flag", {}) if isinstance(athlete, dict) else {}
    return flag.get("alt", "")


def _event_row(event: dict[str, Any]) -> dict[str, Any]:
    competitions = event.get("competitions", [])
    venue = competitions[0].get("venue", {}) if competitions else {}
    address = venue.get("address", {}) if isinstance(venue, dict) else {}
    status = competitions[0].get("status", {}).get("type", {}) if competitions else {}
    broadcast = competitions[0].get("broadcast", "") if competitions else ""
    return {
        "event_id": event.get("id", ""),
        "event_name": event.get("name", ""),
        "event_short_name": event.get("shortName", ""),
        "event_date": event.get("date", ""),
        "season_year": event.get("season", {}).get("year", ""),
        "status": status.get("description", ""),
        "status_state": status.get("state", ""),
        "venue_name": venue.get("fullName", ""),
        "city": address.get("city", ""),
        "state": address.get("state", ""),
        "country": address.get("country", ""),
        "broadcast": broadcast,
        "competitions": len(competitions),
    }


def normalize_espn_scoreboard(payload: dict[str, Any]) -> dict[str, pd.DataFrame]:
    query_dates = payload.get("_query_dates", "default")
    calendar_rows: list[dict[str, Any]] = []
    for league in payload.get("leagues", []):
        for item in league.get("calendar", []):
            calendar_rows.append(
                {
                    "label": item.get("label", ""),
                    "query_dates": query_dates,
                    "start_date": item.get("startDate", ""),
                    "end_date": item.get("endDate", ""),
                    "event_ref": item.get("event", {}).get("$ref", ""),
                }
            )

    event_rows: list[dict[str, Any]] = []
    fight_rows: list[dict[str, Any]] = []
    competitor_rows: list[dict[str, Any]] = []

    for event in payload.get("events", []):
        event_rows.append(_event_row(event))
        event_rows[-1]["query_dates"] = query_dates
        for competition in event.get("competitions", []):
            status = competition.get("status", {}).get("type", {})
            venue = competition.get("venue", {})
            address = venue.get("address", {}) if isinstance(venue, dict) else {}
            competitors = competition.get("competitors", [])
            fighter_names = [
                competitor.get("athlete", {}).get("displayName", "")
                for competitor in sorted(competitors, key=lambda row: row.get("order", 99))
            ]
            fight_rows.append(
                {
                    "event_id": event.get("id", ""),
                    "query_dates": query_dates,
                    "event_name": event.get("name", ""),
                    "competition_id": competition.get("id", ""),
                    "start_date": competition.get("startDate", competition.get("date", "")),
                    "weight_class": competition.get("type", {}).get("abbreviation", ""),
                    "status": status.get("description", ""),
                    "status_state": status.get("state", ""),
                    "status_detail": status.get("detail", ""),
                    "completed": status.get("completed", False),
                    "venue_name": venue.get("fullName", ""),
                    "city": address.get("city", ""),
                    "state": address.get("state", ""),
                    "country": address.get("country", ""),
                    "broadcast": competition.get("broadcast", ""),
                    "fighter_1": fighter_names[0] if len(fighter_names) > 0 else "",
                    "fighter_2": fighter_names[1] if len(fighter_names) > 1 else "",
                    "matchup": " vs. ".join(name for name in fighter_names[:2] if name),
                }
            )

            for competitor in competitors:
                athlete = competitor.get("athlete", {})
                competitor_rows.append(
                    {
                        "event_id": event.get("id", ""),
                        "query_dates": query_dates,
                        "competition_id": competition.get("id", ""),
                        "athlete_id": competitor.get("id", athlete.get("id", "")),
                        "athlete_name": athlete.get("displayName", ""),
                        "athlete_short_name": athlete.get("shortName", ""),
                        "country": _country_name(competitor),
                        "record": _record_summary(competitor),
                        "winner": competitor.get("winner", False),
                        "order": competitor.get("order", ""),
                        "weight_class": competition.get("type", {}).get("abbreviation", ""),
                    }
                )

    return {
        "espn_ufc_calendar": pd.DataFrame(calendar_rows),
        "espn_ufc_events": pd.DataFrame(event_rows),
        "espn_ufc_fights": pd.DataFrame(fight_rows),
        "espn_ufc_competitors": pd.DataFrame(competitor_rows),
    }


def normalize_many_scoreboards(payloads: list[dict[str, Any]]) -> dict[str, pd.DataFrame]:
    frames_by_name: dict[str, list[pd.DataFrame]] = {}
    for payload in payloads:
        normalized = normalize_espn_scoreboard(payload)
        for name, frame in normalized.items():
            frames_by_name.setdefault(name, []).append(frame)

    tables: dict[str, pd.DataFrame] = {}
    for name, frames in frames_by_name.items():
        combined = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
        if name == "espn_ufc_events" and "event_id" in combined:
            combined = combined.drop_duplicates(subset=["event_id"], keep="last")
        elif name == "espn_ufc_fights" and "competition_id" in combined:
            combined = combined.drop_duplicates(subset=["competition_id"], keep="last")
        elif name == "espn_ufc_competitors" and {"competition_id", "athlete_id"}.issubset(combined.columns):
            combined = combined.drop_duplicates(subset=["competition_id", "athlete_id"], keep="last")
        elif name == "espn_ufc_calendar" and "event_ref" in combined:
            combined = combined.drop_duplicates(subset=["event_ref", "start_date"], keep="last")
        tables[name] = combined.reset_index(drop=True)

    if "espn_ufc_events" in tables and not tables["espn_ufc_events"].empty:
        events = tables["espn_ufc_events"].copy()
        events["event_year"] = pd.to_datetime(events["event_date"], errors="coerce").dt.year
        event_counts = events.groupby("event_year", dropna=False).agg(events=("event_id", "nunique")).reset_index()
        fights = tables.get("espn_ufc_fights", pd.DataFrame())
        if not fights.empty:
            fights["event_year"] = pd.to_datetime(fights["start_date"], errors="coerce").dt.year
            fight_counts = fights.groupby("event_year", dropna=False).agg(fights=("competition_id", "nunique")).reset_index()
            event_counts = event_counts.merge(fight_counts, on="event_year", how="left")
        if "fights" not in event_counts.columns:
            event_counts["fights"] = 0
        event_counts["fights"] = event_counts["fights"].fillna(0).astype(int)
        tables["espn_ufc_coverage"] = event_counts.sort_values("event_year")
    else:
        tables["espn_ufc_coverage"] = pd.DataFrame(columns=["event_year", "events", "fights"])

    if {"espn_ufc_fights", "espn_ufc_competitors"}.issubset(tables):
        tables["espn_ufc_analytics_fights"] = build_espn_analytics_fights(
            tables["espn_ufc_fights"],
            tables["espn_ufc_competitors"],
        )
        tables["espn_ufc_fighter_activity"] = build_espn_fighter_activity(
            tables["espn_ufc_fights"],
            tables["espn_ufc_competitors"],
        )

    return tables


def build_espn_analytics_fights(fights: pd.DataFrame, competitors: pd.DataFrame) -> pd.DataFrame:
    if fights.empty:
        return pd.DataFrame()

    winners = competitors[competitors["winner"].astype(str).str.lower().eq("true")].copy()
    winners = winners[["competition_id", "athlete_name", "country", "record"]].rename(
        columns={
            "athlete_name": "winner_name",
            "country": "winner_country",
            "record": "winner_record",
        }
    )

    analytics = fights.merge(winners, on="competition_id", how="left")
    analytics["event_date"] = pd.to_datetime(analytics["start_date"], errors="coerce", utc=True)
    analytics["event_year"] = analytics["event_date"].dt.year
    analytics["status_group"] = analytics["status"].fillna("Unknown")
    analytics["method_group"] = analytics["status_group"]
    analytics["event_country"] = analytics["country"].fillna("Unknown")
    analytics["fight_id"] = analytics["competition_id"].astype(str)
    analytics["is_completed"] = analytics["completed"].astype(str).str.lower().eq("true")
    analytics["is_scheduled"] = analytics["status_state"].astype(str).str.lower().eq("pre")
    analytics["is_finish"] = False
    analytics["is_ko"] = False
    analytics["is_submission"] = False
    analytics["is_decision"] = False
    analytics["fight_minutes"] = None

    columns = [
        "fight_id",
        "event_id",
        "event_name",
        "event_date",
        "event_year",
        "weight_class",
        "method_group",
        "status_group",
        "status",
        "status_state",
        "event_country",
        "venue_name",
        "city",
        "broadcast",
        "fighter_1",
        "fighter_2",
        "matchup",
        "winner_name",
        "winner_country",
        "winner_record",
        "is_completed",
        "is_scheduled",
        "is_finish",
        "is_ko",
        "is_submission",
        "is_decision",
        "fight_minutes",
    ]
    return analytics[columns].sort_values(["event_date", "fight_id"], ascending=[False, True]).reset_index(drop=True)


def build_espn_fighter_activity(fights: pd.DataFrame, competitors: pd.DataFrame) -> pd.DataFrame:
    if fights.empty or competitors.empty:
        return pd.DataFrame()

    frame = competitors.merge(
        fights[
            [
                "competition_id",
                "event_id",
                "event_name",
                "start_date",
                "status",
                "status_state",
                "completed",
                "matchup",
                "broadcast",
            ]
        ],
        on="competition_id",
        how="left",
    )
    frame["event_date"] = pd.to_datetime(frame["start_date"], errors="coerce", utc=True)
    frame["event_year"] = frame["event_date"].dt.year
    frame["winner_bool"] = frame["winner"].astype(str).str.lower().eq("true")
    frame["completed_bool"] = frame["completed"].astype(str).str.lower().eq("true")

    completed = frame[frame["completed_bool"]].sort_values(["athlete_name", "event_date", "competition_id"])
    last_rows = completed.groupby("athlete_name", dropna=False).tail(1)[
        [
            "athlete_name",
            "country",
            "record",
            "weight_class",
            "event_name",
            "event_date",
            "matchup",
            "winner_bool",
        ]
    ].rename(
        columns={
            "record": "latest_record",
            "weight_class": "latest_weight_class",
            "event_name": "last_event_name",
            "event_date": "last_fight_date",
            "matchup": "last_matchup",
            "winner_bool": "won_last_fight",
        }
    )

    grouped = completed.groupby("athlete_name", dropna=False).agg(
        espn_fights=("competition_id", "nunique"),
        espn_wins=("winner_bool", "sum"),
        first_espn_fight_date=("event_date", "min"),
    ).reset_index()
    grouped["espn_win_rate"] = grouped["espn_wins"] / grouped["espn_fights"].replace(0, pd.NA)

    activity = grouped.merge(last_rows, on="athlete_name", how="left")
    activity["days_since_last_fight"] = (
        pd.Timestamp.utcnow() - activity["last_fight_date"]
    ).dt.days
    activity["recency_score"] = 1 - activity["days_since_last_fight"].fillna(9999).clip(0, 730) / 730
    activity["espn_current_score"] = (
        0.45 * activity["recency_score"].fillna(0)
        + 0.35 * activity["espn_win_rate"].fillna(0)
        + 0.20 * (activity["espn_fights"].clip(0, 5) / 5)
    )
    return activity.sort_values(["espn_current_score", "last_fight_date"], ascending=[False, False]).reset_index(drop=True)


def write_espn_snapshot(payload: dict[str, Any], tables: dict[str, pd.DataFrame]) -> dict[str, Path]:
    CURRENT_DIR.mkdir(parents=True, exist_ok=True)
    RAW_ESPN_PATH.parent.mkdir(parents=True, exist_ok=True)
    RAW_ESPN_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    paths = {"raw": RAW_ESPN_PATH}
    for name, frame in tables.items():
        path = CURRENT_DIR / f"{name}.csv"
        frame.to_csv(path, index=False)
        paths[name] = path
    return paths


def update_espn_current(dates: list[str] | None = None) -> dict[str, Path]:
    payloads = fetch_espn_scoreboards(dates=dates)
    tables = normalize_many_scoreboards(payloads)
    snapshot_payload = {"payloads": payloads}
    return write_espn_snapshot(snapshot_payload, tables)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch current/upcoming UFC data from ESPN scoreboard.")
    parser.add_argument("--url", default=ESPN_UFC_SCOREBOARD_URL, help="ESPN UFC scoreboard endpoint.")
    parser.add_argument("--dates", nargs="*", help="ESPN dates values, e.g. 2024 2025 202606 20260601-20260630.")
    parser.add_argument("--years", nargs="*", type=int, help="Years to fetch from ESPN.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    dates = args.dates or ([str(year) for year in args.years] if args.years else None)
    payloads = fetch_espn_scoreboards(args.url, dates=dates)
    tables = normalize_many_scoreboards(payloads)
    paths = write_espn_snapshot({"payloads": payloads}, tables)
    for name, path in paths.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()
