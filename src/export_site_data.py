from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

from .config import ROOT_DIR


PROCESSED_DIR = ROOT_DIR / "data" / "processed"
CURRENT_DIR = ROOT_DIR / "data" / "current"
SITE_DIR = ROOT_DIR / "site"
SITE_DATA_FILE = SITE_DIR / "data.js"
FRONTEND_PUBLIC_DIR = ROOT_DIR / "frontend" / "public"
FRONTEND_DATA_FILE = FRONTEND_PUBLIC_DIR / "data.json"


IMPORTANT_ACTIVE_FIGHTERS = [
    "Islam Makhachev",
    "Ilia Topuria",
    "Khamzat Chimaev",
    "Alexander Volkanovski",
    "Tom Aspinall",
    "Alex Pereira",
    "Dricus Du Plessis",
    "Merab Dvalishvili",
    "Alexandre Pantoja",
    "Jack Della Maddalena",
    "Sean O'Malley",
    "Arman Tsarukyan",
    "Justin Gaethje",
    "Charles Oliveira",
    "Max Holloway",
    "Israel Adesanya",
    "Robert Whittaker",
    "Sean Strickland",
    "Leon Edwards",
    "Kamaru Usman",
    "Shavkat Rakhmonov",
    "Ian Machado Garry",
    "Belal Muhammad",
    "Ciryl Gane",
    "Sergei Pavlovich",
    "Alexander Volkov",
    "Curtis Blaydes",
    "Jailton Almeida",
    "Magomed Ankalaev",
    "Jiri Prochazka",
    "Jamahal Hill",
    "Carlos Ulberg",
    "Brandon Moreno",
    "Brandon Royval",
    "Manel Kape",
    "Tatsuro Taira",
    "Joshua Van",
    "Umar Nurmagomedov",
    "Petr Yan",
    "Cory Sandhagen",
    "Aljamain Sterling",
    "Movsar Evloev",
    "Diego Lopes",
    "Yair Rodriguez",
    "Brian Ortega",
    "Valentina Shevchenko",
    "Alexa Grasso",
    "Zhang Weili",
    "Kayla Harrison",
    "Erin Blanchfield",
    "Manon Fiorot",
    "Maycee Barber",
    "Mackenzie Dern",
    "Rose Namajunas",
    "Tatiana Suarez",
    "Amanda Lemos",
]


STYLE_PRIORS = {
    "Islam Makhachev": ("Elite Grappler", 46, 55, 3.2, 63, 3.8, 82),
    "Ilia Topuria": ("Power Boxer", 64, 54, 1.4, 46, 1.3, 38),
    "Khamzat Chimaev": ("Pressure Grappler", 58, 52, 3.6, 58, 3.5, 84),
    "Alexander Volkanovski": ("Volume Striker", 72, 56, 1.2, 38, 0.9, 30),
    "Tom Aspinall": ("Explosive Finisher", 52, 59, 1.8, 55, 1.7, 49),
    "Alex Pereira": ("Power Kickboxer", 61, 55, 0.3, 25, 0.2, 12),
    "Dricus Du Plessis": ("Pressure Hybrid", 68, 51, 1.8, 48, 1.5, 49),
    "Merab Dvalishvili": ("Pace Wrestler", 55, 47, 6.4, 38, 5.1, 90),
    "Alexandre Pantoja": ("Scrambling Grappler", 50, 49, 2.4, 42, 2.4, 67),
    "Jack Della Maddalena": ("Boxing Striker", 71, 53, 0.7, 34, 0.4, 20),
    "Sean O'Malley": ("Range Striker", 74, 58, 0.5, 45, 0.3, 15),
    "Arman Tsarukyan": ("Wrestling Boxer", 57, 50, 3.4, 48, 3.2, 78),
    "Justin Gaethje": ("Pressure Brawler", 82, 48, 0.2, 25, 0.1, 10),
    "Charles Oliveira": ("Submission Hunter", 54, 51, 2.1, 39, 2.2, 72),
    "Max Holloway": ("Volume Boxer", 94, 48, 0.3, 55, 0.2, 12),
    "Israel Adesanya": ("Counter Striker", 60, 51, 0.2, 14, 0.2, 9),
    "Robert Whittaker": ("Balanced Striker", 59, 47, 1.1, 38, 0.8, 31),
    "Sean Strickland": ("Jab Pressure", 76, 42, 0.4, 32, 0.4, 18),
    "Leon Edwards": ("Technical Southpaw", 58, 53, 1.2, 37, 1.2, 35),
    "Kamaru Usman": ("Wrestling Pressure", 63, 52, 3.0, 45, 4.0, 78),
    "Shavkat Rakhmonov": ("All-Around Finisher", 56, 55, 2.2, 50, 2.3, 62),
    "Ian Machado Garry": ("Range Kickboxer", 66, 55, 0.9, 42, 0.5, 22),
    "Belal Muhammad": ("Control Wrestler", 51, 48, 2.7, 36, 3.4, 74),
    "Ciryl Gane": ("Mobile Heavyweight Striker", 68, 60, 0.6, 50, 0.5, 18),
    "Sergei Pavlovich": ("Power Puncher", 49, 51, 0.2, 20, 0.1, 9),
    "Alexander Volkov": ("Long Range Striker", 64, 56, 0.6, 45, 0.6, 18),
    "Curtis Blaydes": ("Heavyweight Wrestler", 54, 50, 4.8, 53, 4.2, 86),
    "Jailton Almeida": ("Submission Grappler", 34, 58, 3.7, 64, 4.8, 92),
    "Magomed Ankalaev": ("Balanced Southpaw", 55, 54, 1.2, 45, 1.1, 34),
    "Jiri Prochazka": ("Chaos Striker", 83, 56, 0.4, 35, 0.3, 18),
    "Jamahal Hill": ("Power Southpaw", 70, 55, 0.1, 20, 0.1, 8),
    "Carlos Ulberg": ("Kickboxing Striker", 62, 57, 0.5, 38, 0.4, 18),
    "Brandon Moreno": ("Scramble Boxer", 63, 45, 1.6, 42, 1.2, 44),
    "Brandon Royval": ("Submission Scrambler", 58, 43, 1.4, 31, 1.6, 58),
    "Manel Kape": ("Speed Striker", 60, 54, 0.6, 40, 0.4, 19),
    "Tatsuro Taira": ("Grappling Specialist", 41, 52, 2.9, 45, 3.2, 81),
    "Joshua Van": ("Volume Prospect", 67, 52, 0.8, 40, 0.5, 24),
    "Umar Nurmagomedov": ("Chain Wrestler", 47, 49, 4.3, 50, 4.1, 88),
    "Petr Yan": ("Boxing Technician", 71, 53, 1.3, 41, 1.0, 34),
    "Cory Sandhagen": ("Creative Striker", 72, 48, 1.0, 35, 0.8, 28),
    "Aljamain Sterling": ("Back-Take Grappler", 46, 50, 2.1, 45, 3.7, 83),
    "Movsar Evloev": ("Control Grappler", 52, 49, 4.0, 45, 4.5, 86),
    "Diego Lopes": ("Aggressive Finisher", 59, 52, 1.2, 42, 1.1, 44),
    "Yair Rodriguez": ("Dynamic Kicker", 63, 46, 0.8, 28, 0.5, 20),
    "Brian Ortega": ("Submission Specialist", 49, 39, 1.0, 24, 1.8, 68),
    "Valentina Shevchenko": ("Technical Counter Striker", 58, 52, 2.3, 62, 2.2, 58),
    "Alexa Grasso": ("Boxing Grappler", 61, 46, 1.0, 44, 1.0, 35),
    "Zhang Weili": ("Power Pressure", 76, 51, 1.7, 45, 1.6, 48),
    "Kayla Harrison": ("Judo Grappler", 38, 57, 3.8, 60, 5.2, 93),
    "Erin Blanchfield": ("Control Grappler", 44, 47, 3.1, 44, 3.5, 84),
    "Manon Fiorot": ("Distance Striker", 64, 48, 0.6, 38, 0.4, 18),
}


def pct(value: float) -> float:
    return round(float(value) * 100, 1)


def number(value: float, decimals: int = 1) -> float:
    return round(float(value), decimals)


def read_optional_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


def json_records(frame: pd.DataFrame) -> list[dict[str, object]]:
    if frame.empty:
        return []
    return json.loads(frame.to_json(orient="records", date_format="iso"))


def parse_record(record: object) -> tuple[int | None, int | None, int | None]:
    numbers = [int(value) for value in re.findall(r"\d+", str(record or ""))]
    if len(numbers) < 2:
        return None, None, None
    return numbers[0], numbers[1], numbers[2] if len(numbers) > 2 else 0


def style_from_metrics(strikes: float, takedowns: float, control_minutes: float, grappling_score: float) -> str:
    if grappling_score >= 75:
        return "Grappling Specialist"
    if grappling_score >= 58 and strikes >= 55:
        return "Pressure Hybrid"
    if grappling_score >= 58:
        return "Control Grappler"
    if strikes >= 75:
        return "Volume Striker"
    if takedowns >= 2:
        return "Wrestling Boxer"
    if control_minutes >= 2:
        return "Clinch Controller"
    return "Technical Striker"


def build_deep_fighter_style_stats(mart_full: pd.DataFrame) -> pd.DataFrame:
    if mart_full.empty:
        return pd.DataFrame()

    frame = mart_full.copy()
    for column in [
        "sig_strikes_landed",
        "sig_strikes_attempted",
        "takedowns_landed",
        "takedowns_attempted",
        "control_seconds",
        "fight_time_minutes",
        "is_submission_win",
    ]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce").fillna(0)

    grouped = frame.groupby("fighter_name", dropna=False).agg(
        deep_fights=("fight_id", "count"),
        avg_sig_strikes_landed=("sig_strikes_landed", "mean"),
        sig_strikes_landed=("sig_strikes_landed", "sum"),
        sig_strikes_attempted=("sig_strikes_attempted", "sum"),
        avg_takedowns_landed=("takedowns_landed", "mean"),
        takedowns_landed=("takedowns_landed", "sum"),
        takedowns_attempted=("takedowns_attempted", "sum"),
        avg_control_seconds=("control_seconds", "mean"),
        total_control_seconds=("control_seconds", "sum"),
        total_fight_minutes=("fight_time_minutes", "sum"),
        submission_wins=("is_submission_win", "sum"),
    ).reset_index()

    grouped["striking_accuracy"] = grouped["sig_strikes_landed"] / grouped["sig_strikes_attempted"].replace(0, pd.NA)
    grouped["takedown_accuracy"] = grouped["takedowns_landed"] / grouped["takedowns_attempted"].replace(0, pd.NA)
    grouped["avg_control_minutes"] = grouped["avg_control_seconds"] / 60
    grouped["control_share"] = grouped["total_control_seconds"] / (grouped["total_fight_minutes"] * 60).replace(0, pd.NA)
    grouped["submission_rate"] = grouped["submission_wins"] / grouped["deep_fights"].replace(0, pd.NA)
    grouped["grappling_score"] = (
        42 * (grouped["avg_takedowns_landed"].clip(0, 4) / 4)
        + 34 * (grouped["avg_control_minutes"].clip(0, 4) / 4)
        + 24 * grouped["submission_rate"].fillna(0).clip(0, 1)
    )
    grouped["fight_style"] = grouped.apply(
        lambda row: style_from_metrics(
            float(row["avg_sig_strikes_landed"] or 0),
            float(row["avg_takedowns_landed"] or 0),
            float(row["avg_control_minutes"] or 0),
            float(row["grappling_score"] or 0),
        ),
        axis=1,
    )
    grouped["style_source"] = "deep sample"
    return grouped


def build_fighter_profiles(
    espn_fighter_activity: pd.DataFrame,
    espn_competitors: pd.DataFrame,
    deep_style_stats: pd.DataFrame | None = None,
) -> pd.DataFrame:
    if espn_fighter_activity.empty:
        return pd.DataFrame()

    profiles = espn_fighter_activity.copy()
    for column in ["espn_fights", "espn_wins", "espn_win_rate", "recency_score", "espn_current_score", "days_since_last_fight"]:
        profiles[column] = pd.to_numeric(profiles[column], errors="coerce")

    if not espn_competitors.empty:
        id_lookup = (
            espn_competitors[["athlete_name", "athlete_id"]]
            .dropna()
            .drop_duplicates("athlete_name", keep="last")
        )
        profiles = profiles.merge(id_lookup, on="athlete_name", how="left")
    else:
        profiles["athlete_id"] = pd.NA

    priority = {name: index for index, name in enumerate(IMPORTANT_ACTIVE_FIGHTERS)}
    profiles["priority_rank"] = profiles["athlete_name"].map(priority)
    profiles["is_priority"] = profiles["priority_rank"].notna()
    profiles["days_since_last_fight"] = profiles["days_since_last_fight"].fillna(9999)

    active_pool = profiles[
        profiles["days_since_last_fight"].le(1095)
        & profiles["espn_fights"].ge(3)
        & profiles["latest_record"].notna()
    ].copy()
    if active_pool.empty:
        active_pool = profiles[profiles["espn_fights"].ge(3)].copy()

    priority_rows = active_pool[active_pool["is_priority"]].sort_values(["priority_rank", "espn_current_score"], ascending=[True, False])
    filler_rows = active_pool[~active_pool["athlete_name"].isin(priority_rows["athlete_name"])].sort_values(
        ["espn_current_score", "espn_fights"],
        ascending=[False, False],
    )
    selected = pd.concat([priority_rows, filler_rows], ignore_index=True).head(50).copy()

    record_parts = selected["latest_record"].map(parse_record)
    selected["record_wins"] = record_parts.map(lambda value: value[0])
    selected["record_losses"] = record_parts.map(lambda value: value[1])
    selected["record_draws"] = record_parts.map(lambda value: value[2])
    selected["ufc_win_rate"] = selected["espn_win_rate"].fillna(0)
    selected["experience_score"] = (selected["espn_fights"].clip(0, 30) / 30).fillna(0)
    selected["activity_score"] = (selected["espn_fights"].clip(0, 12) / 12).fillna(0)
    selected["importance_score"] = selected["priority_rank"].map(
        lambda value: 1 - (float(value) / max(len(IMPORTANT_ACTIVE_FIGHTERS) - 1, 1)) if pd.notna(value) else 0.35
    )
    selected["matchup_score"] = (
        0.38 * selected["ufc_win_rate"].fillna(0)
        + 0.22 * selected["recency_score"].fillna(0)
        + 0.18 * selected["experience_score"].fillna(0)
        + 0.12 * selected["activity_score"].fillna(0)
        + 0.10 * selected["importance_score"].fillna(0)
    )

    if deep_style_stats is not None and not deep_style_stats.empty:
        selected = selected.merge(deep_style_stats, left_on="athlete_name", right_on="fighter_name", how="left", suffixes=("", "_deep"))
    else:
        selected["deep_fights"] = pd.NA

    for column, default in [
        ("avg_sig_strikes_landed", 0),
        ("striking_accuracy", 0),
        ("avg_takedowns_landed", 0),
        ("takedown_accuracy", 0),
        ("avg_control_minutes", 0),
        ("grappling_score", 0),
        ("fight_style", ""),
        ("style_source", ""),
    ]:
        if column not in selected:
            selected[column] = default

    for index, row in selected.iterrows():
        prior = STYLE_PRIORS.get(row["athlete_name"])
        has_deep_style = pd.notna(row.get("deep_fights")) and float(row.get("deep_fights") or 0) > 0
        if prior:
            style, strikes, strike_acc, takedowns, td_acc, control_min, grappling = prior
            selected.at[index, "fight_style"] = style
            selected.at[index, "avg_sig_strikes_landed"] = strikes
            selected.at[index, "striking_accuracy"] = strike_acc / 100
            selected.at[index, "avg_takedowns_landed"] = takedowns
            selected.at[index, "takedown_accuracy"] = td_acc / 100
            selected.at[index, "avg_control_minutes"] = control_min
            selected.at[index, "grappling_score"] = grappling
            selected.at[index, "style_source"] = "style prior + deep sample" if has_deep_style else "style prior"
        elif has_deep_style:
            selected.at[index, "style_source"] = "deep sample"
        else:
            selected.at[index, "fight_style"] = "Activity Profile"
            selected.at[index, "avg_sig_strikes_landed"] = 45
            selected.at[index, "striking_accuracy"] = 0.45
            selected.at[index, "avg_takedowns_landed"] = 1
            selected.at[index, "takedown_accuracy"] = 0.35
            selected.at[index, "avg_control_minutes"] = 1
            selected.at[index, "grappling_score"] = 35
            selected.at[index, "style_source"] = "fallback estimate"

    style_strength = (
        0.35 * (pd.to_numeric(selected["avg_sig_strikes_landed"], errors="coerce").fillna(0).clip(0, 95) / 95)
        + 0.20 * pd.to_numeric(selected["striking_accuracy"], errors="coerce").fillna(0).clip(0, 1)
        + 0.25 * (pd.to_numeric(selected["grappling_score"], errors="coerce").fillna(0).clip(0, 100) / 100)
        + 0.20 * (pd.to_numeric(selected["avg_control_minutes"], errors="coerce").fillna(0).clip(0, 5) / 5)
    )
    selected["matchup_score"] = 0.78 * selected["matchup_score"] + 0.22 * style_strength

    selected["fighter_name"] = selected["athlete_name"]
    selected["photo_url"] = selected["athlete_id"].map(
        lambda value: f"https://a.espncdn.com/i/headshots/mma/players/full/{int(float(value))}.png"
        if pd.notna(value) and str(value).strip()
        else ""
    )
    selected["first_fight_date"] = selected["first_espn_fight_date"].map(lambda value: str(value)[:10] if pd.notna(value) else "")
    selected["last_fight_date"] = selected["last_fight_date"].map(lambda value: str(value)[:10] if pd.notna(value) else "")
    selected["win_rate"] = selected["ufc_win_rate"].map(pct)
    selected["recency_rate"] = selected["recency_score"].fillna(0).map(pct)
    selected["avg_sig_strikes_landed"] = pd.to_numeric(selected["avg_sig_strikes_landed"], errors="coerce").fillna(0).map(lambda value: number(value, 1))
    selected["striking_accuracy"] = pd.to_numeric(selected["striking_accuracy"], errors="coerce").fillna(0).map(pct)
    selected["avg_takedowns_landed"] = pd.to_numeric(selected["avg_takedowns_landed"], errors="coerce").fillna(0).map(lambda value: number(value, 2))
    selected["takedown_accuracy"] = pd.to_numeric(selected["takedown_accuracy"], errors="coerce").fillna(0).map(pct)
    selected["avg_control_minutes"] = pd.to_numeric(selected["avg_control_minutes"], errors="coerce").fillna(0).map(lambda value: number(value, 2))
    selected["grappling_score"] = pd.to_numeric(selected["grappling_score"], errors="coerce").fillna(0).map(lambda value: number(value, 1))
    selected["matchup_score"] = selected["matchup_score"].map(lambda value: number(value, 4))
    selected["espn_fights"] = selected["espn_fights"].fillna(0).astype(int)
    selected["espn_wins"] = selected["espn_wins"].fillna(0).astype(int)
    selected["record_wins"] = selected["record_wins"].fillna(0).astype(int)
    selected["record_losses"] = selected["record_losses"].fillna(0).astype(int)
    selected["record_draws"] = selected["record_draws"].fillna(0).astype(int)

    return selected[
        [
            "fighter_name",
            "athlete_id",
            "photo_url",
            "country",
            "latest_weight_class",
            "latest_record",
            "record_wins",
            "record_losses",
            "record_draws",
            "espn_fights",
            "espn_wins",
            "win_rate",
            "recency_rate",
            "first_fight_date",
            "last_fight_date",
            "matchup_score",
            "fight_style",
            "style_source",
            "avg_sig_strikes_landed",
            "striking_accuracy",
            "avg_takedowns_landed",
            "takedown_accuracy",
            "avg_control_minutes",
            "grappling_score",
            "importance_score",
            "experience_score",
            "activity_score",
        ]
    ].fillna("")


def build_project_data(processed_dir: Path = PROCESSED_DIR) -> dict[str, object]:
    fact = pd.read_csv(processed_dir / "fact_fights.csv")
    mart = pd.read_csv(processed_dir / "mart_fighter_fight_results.csv")
    fighters = pd.read_csv(processed_dir / "dim_fighters.csv")
    events = pd.read_csv(processed_dir / "dim_events.csv")
    weight_classes = pd.read_csv(processed_dir / "dim_weight_classes.csv")
    methods = pd.read_csv(processed_dir / "dim_methods.csv")
    locations = pd.read_csv(processed_dir / "dim_locations.csv")
    active_fighters = read_optional_csv(processed_dir / "mart_active_fighters.csv")
    data_freshness = read_optional_csv(processed_dir / "mart_data_freshness.csv")
    espn_events = read_optional_csv(CURRENT_DIR / "espn_ufc_events.csv")
    espn_fights = read_optional_csv(CURRENT_DIR / "espn_ufc_fights.csv")
    espn_competitors = read_optional_csv(CURRENT_DIR / "espn_ufc_competitors.csv")
    espn_coverage = read_optional_csv(CURRENT_DIR / "espn_ufc_coverage.csv")
    espn_analytics_fights = read_optional_csv(CURRENT_DIR / "espn_ufc_analytics_fights.csv")
    espn_fighter_activity = read_optional_csv(CURRENT_DIR / "espn_ufc_fighter_activity.csv")

    fact_full = (
        fact.merge(weight_classes, on="weight_class_key", how="left")
        .merge(methods, on="method_key", how="left")
        .merge(events, on="event_key", how="left")
        .merge(locations, on="location_key", how="left")
    )
    mart_full = (
        mart.merge(fighters[["fighter_key", "fighter_name", "country"]], on="fighter_key", how="left")
        .merge(weight_classes[["weight_class_key", "weight_class"]], on="weight_class_key", how="left")
    )
    deep_style_stats = build_deep_fighter_style_stats(mart_full)

    fighter_summary = (
        mart_full.groupby(["fighter_name", "country"], dropna=False)
        .agg(
            fights=("fight_id", "count"),
            wins=("is_winner", "sum"),
            finish_wins=("is_finish_win", "sum"),
            sig_strikes_per_minute=("sig_strikes_per_minute", "mean"),
            takedown_accuracy=("takedown_accuracy", "mean"),
        )
        .reset_index()
    )
    fighter_summary["win_rate"] = fighter_summary["wins"] / fighter_summary["fights"]
    fighter_summary["finish_rate"] = fighter_summary["finish_wins"] / fighter_summary["wins"].replace(0, pd.NA)
    fighter_summary["finish_rate"] = pd.to_numeric(fighter_summary["finish_rate"], errors="coerce")
    fighter_summary["sig_strikes_per_minute"] = pd.to_numeric(
        fighter_summary["sig_strikes_per_minute"],
        errors="coerce",
    )
    fighter_summary["takedown_accuracy"] = pd.to_numeric(fighter_summary["takedown_accuracy"], errors="coerce")
    max_spm = fighter_summary["sig_strikes_per_minute"].max()
    fighter_summary["dominance_score"] = (
        0.45 * fighter_summary["win_rate"]
        + 0.30 * fighter_summary["finish_rate"].fillna(0)
        + 0.15 * (fighter_summary["sig_strikes_per_minute"] / max_spm).fillna(0)
        + 0.10 * fighter_summary["takedown_accuracy"].fillna(0)
    )

    top_fighters = (
        fighter_summary.sort_values(["dominance_score", "fights"], ascending=[False, False])
        .head(6)
        .assign(
            win_rate=lambda frame: frame["win_rate"].map(pct),
            finish_rate=lambda frame: frame["finish_rate"].fillna(0).map(pct),
            sig_strikes_per_minute=lambda frame: frame["sig_strikes_per_minute"].fillna(0).map(lambda x: number(x, 2)),
            dominance_score=lambda frame: frame["dominance_score"].map(lambda x: number(x, 3)),
        )
    )
    top_fighter_columns = [
        "fighter_name",
        "country",
        "fights",
        "wins",
        "win_rate",
        "finish_rate",
        "sig_strikes_per_minute",
        "dominance_score",
    ]
    site_top_fighters = top_fighters[top_fighter_columns].copy()
    top_fighters_mode = "deep_stats"

    if not espn_fighter_activity.empty:
        espn_top = espn_fighter_activity[pd.to_numeric(espn_fighter_activity["espn_fights"], errors="coerce").ge(3)].copy()
        if not espn_top.empty:
            espn_top["espn_fights"] = pd.to_numeric(espn_top["espn_fights"], errors="coerce").fillna(0)
            espn_top["espn_wins"] = pd.to_numeric(espn_top["espn_wins"], errors="coerce").fillna(0)
            espn_top["espn_win_rate"] = pd.to_numeric(espn_top["espn_win_rate"], errors="coerce").fillna(0)
            espn_top["recency_score"] = pd.to_numeric(espn_top["recency_score"], errors="coerce").fillna(0)
            espn_top["espn_current_score"] = pd.to_numeric(espn_top["espn_current_score"], errors="coerce").fillna(0)
            espn_top = (
                espn_top.sort_values(["espn_current_score", "last_fight_date", "espn_fights"], ascending=[False, False, False])
                .head(8)
                .assign(
                    fighter_name=lambda frame: frame["athlete_name"],
                    fights=lambda frame: frame["espn_fights"].astype(int),
                    wins=lambda frame: frame["espn_wins"].astype(int),
                    win_rate=lambda frame: frame["espn_win_rate"].map(pct),
                    finish_rate=lambda frame: frame["recency_score"].map(pct),
                    sig_strikes_per_minute=lambda frame: frame["espn_fights"].map(lambda x: number(x, 1)),
                    dominance_score=lambda frame: frame["espn_current_score"].map(lambda x: number(x, 3)),
                )
            )
            site_top_fighters = espn_top[top_fighter_columns]
            top_fighters_mode = "espn_activity"

    weight_summary = (
        fact_full.groupby("weight_class", dropna=False)
        .agg(
            fights=("fight_id", "count"),
            knockout_rate=("is_ko", "mean"),
            submission_rate=("is_submission", "mean"),
            finish_rate=("is_finish", "mean"),
        )
        .reset_index()
        .assign(
            knockout_rate=lambda frame: frame["knockout_rate"].map(pct),
            submission_rate=lambda frame: frame["submission_rate"].map(pct),
            finish_rate=lambda frame: frame["finish_rate"].map(pct),
        )
        .sort_values(["fights", "finish_rate"], ascending=[False, False])
    )

    method_mix = (
        fact_full.groupby("method_group", dropna=False)
        .size()
        .reset_index(name="fights")
        .sort_values("fights", ascending=False)
    )

    deep_method_by_division = (
        fact_full.groupby(["weight_class", "method_group"], dropna=False)
        .size()
        .reset_index(name="fights")
    )
    division_totals = deep_method_by_division.groupby("weight_class")["fights"].sum().rename("division_fights")
    deep_method_by_division = deep_method_by_division.merge(division_totals, on="weight_class", how="left")
    deep_method_by_division["method_rate"] = deep_method_by_division["fights"] / deep_method_by_division["division_fights"].replace(0, pd.NA)
    deep_method_by_division["method_rate"] = deep_method_by_division["method_rate"].fillna(0).map(pct)

    yearly = (
        fact_full.groupby("event_year", dropna=False)
        .agg(fights=("fight_id", "count"), finish_rate=("is_finish", "mean"))
        .reset_index()
        .assign(finish_rate=lambda frame: frame["finish_rate"].map(pct))
        .sort_values("event_year")
    )

    event_summary = (
        fact_full.groupby(["event_name", "event_date"], dropna=False)
        .agg(
            fights=("fight_id", "count"),
            finishes=("is_finish", "sum"),
            knockouts=("is_ko", "sum"),
            submissions=("is_submission", "sum"),
        )
        .reset_index()
        .sort_values(["finishes", "event_date"], ascending=[False, False])
        .head(6)
    )

    country_summary = (
        mart_full.groupby("country", dropna=False)
        .agg(
            fighters=("fighter_key", "nunique"),
            wins=("is_winner", "sum"),
        )
        .reset_index()
    )
    title_winners = mart_full[mart_full["is_title_fight"] & mart_full["is_winner"]]
    title_by_country = title_winners.groupby("country").size().rename("title_wins")
    country_summary = country_summary.merge(
        title_by_country,
        on="country",
        how="left",
    )
    country_summary["title_wins"] = country_summary["title_wins"].fillna(0).astype(int)
    country_summary = country_summary.sort_values(["title_wins", "wins"], ascending=[False, False]).head(6)

    deep_filter_fights = fact_full[
        [
            "fight_id",
            "event_name",
            "event_year",
            "weight_class",
            "method_group",
            "country",
            "is_finish",
            "is_ko",
            "is_submission",
            "is_decision",
            "elapsed_seconds",
        ]
    ].copy()
    deep_filter_fights["fight_minutes"] = (deep_filter_fights["elapsed_seconds"] / 60).round(2)
    deep_filter_fights = deep_filter_fights.drop(columns=["elapsed_seconds"]).rename(columns={"country": "event_country"})

    if not espn_analytics_fights.empty:
        filter_fights = espn_analytics_fights.copy()
        analytics_mode = "espn_schedule"
    else:
        filter_fights = deep_filter_fights
        analytics_mode = "deep_stats"

    available_filters = {
        "years": sorted(int(year) for year in fact_full["event_year"].dropna().unique()),
        "weightClasses": sorted(str(value) for value in filter_fights["weight_class"].dropna().unique()),
        "methodGroups": sorted(str(value) for value in filter_fights["method_group"].dropna().unique()),
        "countries": sorted(str(value) for value in filter_fights["event_country"].dropna().unique()),
    }
    if "event_year" in filter_fights:
        available_filters["years"] = sorted(int(year) for year in filter_fights["event_year"].dropna().unique())
    event_count_column = "event_id" if "event_id" in filter_fights else "event_name"
    fighter_profiles = build_fighter_profiles(espn_fighter_activity, espn_competitors, deep_style_stats)
    if not fighter_profiles.empty:
        site_top_fighters = (
            fighter_profiles.head(8)
            .rename(
                columns={
                    "espn_fights": "fights",
                    "espn_wins": "wins",
                    "recency_rate": "finish_rate",
                    "matchup_score": "dominance_score",
                }
            )
            .assign(sig_strikes_per_minute=lambda frame: frame["fights"])
        )[top_fighter_columns]
        top_fighters_mode = "featured_active"

    next_event_id = None
    next_event_fights = espn_fights.head(16)
    selected_event = pd.DataFrame()
    if not espn_events.empty:
        espn_events["event_datetime"] = pd.to_datetime(espn_events["event_date"], errors="coerce", utc=True)
        now = pd.Timestamp.utcnow()
        upcoming = espn_events[espn_events["event_datetime"].ge(now)].sort_values("event_datetime")
        selected_event = upcoming.head(1) if not upcoming.empty else espn_events.sort_values("event_datetime", ascending=False).head(1)
        next_event_id = selected_event["event_id"].iloc[0] if not selected_event.empty else None
        if next_event_id and not espn_fights.empty:
            next_event_fights = espn_fights[espn_fights["event_id"].astype(str).eq(str(next_event_id))].head(16)

    espn_summary = {
        "events": int(len(espn_events)) if not espn_events.empty else 0,
        "fights": int(len(espn_fights)) if not espn_fights.empty else 0,
        "competitors": int(espn_competitors["athlete_id"].nunique()) if not espn_competitors.empty and "athlete_id" in espn_competitors else 0,
        "years": sorted(int(year) for year in espn_coverage["event_year"].dropna().unique()) if not espn_coverage.empty else [],
        "nextEvent": selected_event["event_name"].iloc[0] if not espn_events.empty and not selected_event.empty else None,
        "nextEventDate": selected_event["event_date"].iloc[0] if not espn_events.empty and not selected_event.empty else None,
    }
    if espn_summary["years"]:
        espn_summary["yearRange"] = f"{min(espn_summary['years'])}-{max(espn_summary['years'])}"

    latest_completed = None
    latest_completed_days = None
    coverage_start = None
    coverage_through = None
    if not espn_analytics_fights.empty:
        espn_analytics_fights["event_datetime"] = pd.to_datetime(espn_analytics_fights["event_date"], errors="coerce", utc=True)
        completed_events = espn_analytics_fights[espn_analytics_fights["is_completed"].astype(bool)]
        if not completed_events.empty:
            latest_completed = completed_events["event_datetime"].max()
            latest_completed_days = int((pd.Timestamp.utcnow() - latest_completed).days)
        coverage_start = espn_analytics_fights["event_datetime"].min()
        coverage_through = espn_analytics_fights["event_datetime"].max()

    active_fighters_display = active_fighters.copy()
    if not active_fighters_display.empty and not espn_fighter_activity.empty:
        active_fighters_display = active_fighters_display.merge(
            espn_fighter_activity,
            left_on="fighter_name",
            right_on="athlete_name",
            how="left",
            suffixes=("", "_espn"),
        )
        active_fighters_display["last_fight_date"] = active_fighters_display["last_fight_date_espn"].combine_first(
            active_fighters_display["last_fight_date"]
        )
        active_fighters_display["days_since_last_fight"] = active_fighters_display["days_since_last_fight_espn"].combine_first(
            active_fighters_display["days_since_last_fight"]
        )
        active_fighters_display["fights_last_730_days"] = active_fighters_display["espn_fights"].combine_first(
            active_fighters_display["fights_last_730_days"]
        )
        active_fighters_display["recent_win_rate"] = active_fighters_display["espn_win_rate"].combine_first(
            active_fighters_display["recent_win_rate"]
        )
        active_fighters_display["current_relevance_score"] = active_fighters_display["espn_current_score"].combine_first(
            active_fighters_display["current_relevance_score"]
        )
        active_fighters_display["activity_source"] = active_fighters_display["espn_fights"].notna().map(
            lambda value: "ESPN activity" if value else "Warehouse sample"
        )
        active_fighters_display = active_fighters_display.sort_values(
            ["current_relevance_score", "last_fight_date"],
            ascending=[False, False],
        )
        recent_display = active_fighters_display[
            pd.to_numeric(active_fighters_display["days_since_last_fight"], errors="coerce").le(730)
        ]
        if not recent_display.empty:
            active_fighters_display = recent_display

    return {
        "generatedFrom": "data/current ESPN + data/processed",
        "analyticsMode": analytics_mode,
        "filters": available_filters,
        "summary": {
            "fights": int(len(filter_fights)),
            "deepStatsFights": int(len(fact)),
            "fighters": int(len(fighters)),
            "activeFighters": int(len(active_fighters)) if not active_fighters.empty else 0,
            "events": int(filter_fights[event_count_column].nunique()) if event_count_column in filter_fights else int(len(events)),
            "finishRate": pct(fact["is_finish"].mean()),
            "koRate": pct(fact["is_ko"].mean()),
            "submissionRate": pct(fact["is_submission"].mean()),
            "avgFightMinutes": number(fact["elapsed_seconds"].mean() / 60, 1),
            "titleFights": int(fact["is_title_fight"].sum()),
            "latestEventDate": latest_completed.date().isoformat() if latest_completed is not None else (data_freshness["latest_event_date"].iloc[0] if not data_freshness.empty else None),
            "daysSinceLatestEvent": latest_completed_days if latest_completed_days is not None else (int(data_freshness["days_since_latest_event"].iloc[0]) if not data_freshness.empty else None),
            "freshnessStatus": "fresh" if latest_completed_days is not None and latest_completed_days <= 30 else (data_freshness["freshness_status"].iloc[0] if not data_freshness.empty else "unknown"),
            "coverageStartDate": coverage_start.date().isoformat() if coverage_start is not None else None,
            "coverageThroughDate": coverage_through.date().isoformat() if coverage_through is not None else None,
        },
        "topFightersMode": top_fighters_mode,
        "topFighters": json_records(site_top_fighters),
        "weightClasses": json_records(weight_summary),
        "methodMix": json_records(method_mix),
        "deepMethodByDivision": json_records(deep_method_by_division),
        "deepMethodMix": json_records(method_mix),
        "yearly": json_records(yearly),
        "events": json_records(event_summary),
        "countries": json_records(country_summary),
        "fights": json_records(filter_fights),
        "fighterProfiles": json_records(fighter_profiles),
        "activeFighters": json_records(active_fighters_display.head(10)) if not active_fighters_display.empty else [],
        "espn": {
            "summary": espn_summary,
            "events": json_records(espn_events.head(8)),
            "fights": json_records(next_event_fights),
            "competitors": json_records(espn_competitors.head(40)),
            "coverage": json_records(espn_coverage),
        },
    }


def write_site_data() -> Path:
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    FRONTEND_PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    data = build_project_data()
    payload = json.dumps(data, indent=2, allow_nan=False)
    SITE_DATA_FILE.write_text(f"window.UFC_PROJECT_DATA = {payload};\n", encoding="utf-8")
    FRONTEND_DATA_FILE.write_text(f"{payload}\n", encoding="utf-8")
    return SITE_DATA_FILE


if __name__ == "__main__":
    output = write_site_data()
    print(f"Wrote {output}")
