from __future__ import annotations

import hashlib
import re
from pathlib import Path

import numpy as np
import pandas as pd

from .config import COUNTRY_CENTROIDS, METHOD_GROUPS, PATHS, ROUND_SECONDS, WEIGHT_CLASS_LIMITS_LBS, ensure_directories


UNKNOWN = "Unknown"


def clean_text(value: object, default: str = UNKNOWN) -> str:
    if pd.isna(value):
        return default
    text = re.sub(r"\s+", " ", str(value).strip())
    return text if text else default


def slugify(value: object) -> str:
    text = clean_text(value, default="unknown").lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-") or "unknown"


def stable_hash(*values: object, length: int = 16) -> str:
    joined = "||".join(clean_text(value, default="") for value in values)
    return hashlib.sha1(joined.encode("utf-8")).hexdigest()[:length]


def parse_seconds(value: object) -> float:
    if pd.isna(value):
        return np.nan
    text = str(value).strip()
    if not text:
        return np.nan
    if ":" in text:
        minutes, seconds = text.split(":", 1)
        return int(minutes) * 60 + int(seconds)
    return float(text)


def parse_scheduled_rounds(value: object, is_title_fight: bool = False) -> int:
    if pd.isna(value) or str(value).strip() == "":
        return 5 if is_title_fight else 3
    text = str(value)
    match = re.search(r"(\d+)", text)
    if match:
        return int(match.group(1))
    return 5 if is_title_fight else 3


def standardize_bool(value: object) -> bool:
    if isinstance(value, bool):
        return value
    if pd.isna(value):
        return False
    return str(value).strip().lower() in {"1", "true", "t", "yes", "y", "title"}


def standardize_weight_class(value: object) -> str:
    text = clean_text(value)
    replacements = {
        "Women's Strawweight Bout": "Women's Strawweight",
        "Women's Flyweight Bout": "Women's Flyweight",
        "Women's Bantamweight Bout": "Women's Bantamweight",
        "Women's Featherweight Bout": "Women's Featherweight",
        "Light Heavyweight Bout": "Light Heavyweight",
        "Catch Weight Bout": "Catch Weight",
        "Open Weight Bout": "Open Weight",
    }
    text = text.replace(" Bout", "")
    return replacements.get(text, text if text in WEIGHT_CLASS_LIMITS_LBS else text)


def method_group(method: object) -> str:
    text = clean_text(method).lower()
    for group, tokens in METHOD_GROUPS.items():
        if any(token in text for token in tokens):
            return group
    return "Other"


def event_type(event_name: object) -> str:
    name = clean_text(event_name, default="").lower()
    if "fight night" in name:
        return "Fight Night"
    if "on espn" in name or "on abc" in name or "on fox" in name or "on fuel" in name:
        return "TV Card"
    if "ultimate fighter" in name or "tuf" in name:
        return "TUF Finale"
    if re.search(r"\bufc\s+\d+", name):
        return "PPV"
    return "Other"


def split_location(location: object) -> tuple[str, str, str]:
    text = clean_text(location)
    parts = [part.strip() for part in text.split(",") if part.strip()]
    if len(parts) >= 3:
        return parts[0], parts[1], parts[-1]
    if len(parts) == 2:
        return parts[0], "", parts[1]
    if len(parts) == 1:
        return parts[0], "", UNKNOWN
    return UNKNOWN, "", UNKNOWN


def ensure_columns(df: pd.DataFrame, columns: dict[str, object]) -> pd.DataFrame:
    result = df.copy()
    for column, default in columns.items():
        if column not in result.columns:
            result[column] = default
    return result


def fill_blank_from_series(target: pd.Series, fallback: pd.Series) -> pd.Series:
    cleaned_target = target.map(lambda value: clean_text(value, default=""))
    cleaned_fallback = fallback.map(lambda value: clean_text(value, default=""))
    return cleaned_target.where(cleaned_target.ne(""), cleaned_fallback)


def prepare_fights(raw_fights: pd.DataFrame) -> pd.DataFrame:
    defaults = {
        "event_name": UNKNOWN,
        "event_date": pd.NaT,
        "location": UNKNOWN,
        "city": "",
        "state_region": "",
        "country": "",
        "weight_class": UNKNOWN,
        "is_title_fight": False,
        "red_fighter": UNKNOWN,
        "blue_fighter": UNKNOWN,
        "winner": "",
        "method": UNKNOWN,
        "finish_round": np.nan,
        "finish_time": np.nan,
        "scheduled_rounds": np.nan,
        "red_sig_strikes_landed": np.nan,
        "red_sig_strikes_attempted": np.nan,
        "blue_sig_strikes_landed": np.nan,
        "blue_sig_strikes_attempted": np.nan,
        "red_takedowns_landed": np.nan,
        "red_takedowns_attempted": np.nan,
        "blue_takedowns_landed": np.nan,
        "blue_takedowns_attempted": np.nan,
        "red_control_seconds": np.nan,
        "blue_control_seconds": np.nan,
    }
    fights = ensure_columns(raw_fights, defaults)

    text_columns = ["event_name", "location", "red_fighter", "blue_fighter", "winner", "method"]
    for column in text_columns:
        fights[column] = fights[column].map(lambda value: clean_text(value, default="" if column == "winner" else UNKNOWN))

    fights["event_date"] = pd.to_datetime(fights["event_date"], errors="coerce")
    fights["is_title_fight"] = fights["is_title_fight"].map(standardize_bool)
    fights["weight_class"] = fights["weight_class"].map(standardize_weight_class)
    fights["method_group"] = fights["method"].map(method_group)
    fights["finish_round"] = pd.to_numeric(fights["finish_round"], errors="coerce")
    fights["finish_time_seconds"] = fights["finish_time"].map(parse_seconds)
    fights["scheduled_rounds"] = fights.apply(
        lambda row: parse_scheduled_rounds(row["scheduled_rounds"], row["is_title_fight"]),
        axis=1,
    )
    fights["scheduled_seconds"] = fights["scheduled_rounds"] * ROUND_SECONDS

    fights["elapsed_seconds"] = (
        (fights["finish_round"].fillna(fights["scheduled_rounds"]) - 1) * ROUND_SECONDS
        + fights["finish_time_seconds"].fillna(ROUND_SECONDS)
    )
    fights["elapsed_seconds"] = fights["elapsed_seconds"].clip(lower=0, upper=fights["scheduled_seconds"])

    for column in [
        "red_sig_strikes_landed",
        "red_sig_strikes_attempted",
        "blue_sig_strikes_landed",
        "blue_sig_strikes_attempted",
        "red_takedowns_landed",
        "red_takedowns_attempted",
        "blue_takedowns_landed",
        "blue_takedowns_attempted",
        "red_control_seconds",
        "blue_control_seconds",
    ]:
        fights[column] = pd.to_numeric(fights[column], errors="coerce")

    location_parts = fights["location"].map(split_location)
    fights["city"] = fill_blank_from_series(fights["city"], location_parts.map(lambda x: x[0]))
    fights["state_region"] = fill_blank_from_series(fights["state_region"], location_parts.map(lambda x: x[1]))
    fights["country"] = fill_blank_from_series(fights["country"], location_parts.map(lambda x: x[2]))

    fights["city"] = fights["city"].map(lambda value: clean_text(value))
    fights["state_region"] = fights["state_region"].map(lambda value: clean_text(value, default=""))
    fights["country"] = fights["country"].map(lambda value: clean_text(value))

    fights["result"] = fights.apply(_fight_result, axis=1)
    fights["is_finish"] = fights["method_group"].isin(["KO/TKO", "Submission", "Disqualification"])
    fights["is_ko"] = fights["method_group"].eq("KO/TKO")
    fights["is_submission"] = fights["method_group"].eq("Submission")
    fights["is_decision"] = fights["method_group"].eq("Decision")
    fights["event_type"] = fights["event_name"].map(event_type)

    fights["fight_id"] = fights.apply(
        lambda row: stable_hash(
            row["event_name"],
            row["event_date"].date() if pd.notna(row["event_date"]) else "",
            row["red_fighter"],
            row["blue_fighter"],
            row["weight_class"],
        ),
        axis=1,
    )

    fights["total_sig_strikes_landed"] = fights[["red_sig_strikes_landed", "blue_sig_strikes_landed"]].sum(axis=1, min_count=1)
    fights["total_sig_strikes_attempted"] = fights[["red_sig_strikes_attempted", "blue_sig_strikes_attempted"]].sum(axis=1, min_count=1)
    fights["total_takedowns_landed"] = fights[["red_takedowns_landed", "blue_takedowns_landed"]].sum(axis=1, min_count=1)
    fights["total_takedowns_attempted"] = fights[["red_takedowns_attempted", "blue_takedowns_attempted"]].sum(axis=1, min_count=1)

    return fights.drop_duplicates(subset=["fight_id"]).reset_index(drop=True)


def _fight_result(row: pd.Series) -> str:
    winner = clean_text(row.get("winner"), default="").lower()
    red = clean_text(row.get("red_fighter"), default="").lower()
    blue = clean_text(row.get("blue_fighter"), default="").lower()
    method = clean_text(row.get("method"), default="").lower()

    if "draw" in winner or "draw" in method:
        return "draw"
    if "no contest" in winner or "no contest" in method or winner == "nc":
        return "no_contest"
    if winner == red:
        return "red_win"
    if winner == blue:
        return "blue_win"
    return "unknown"


def build_dim_fighters(fights: pd.DataFrame, raw_fighters: pd.DataFrame | None) -> pd.DataFrame:
    names = pd.concat([fights["red_fighter"], fights["blue_fighter"]], ignore_index=True)
    dim = pd.DataFrame({"fighter_name": sorted(names.dropna().map(clean_text).unique())})
    dim["fighter_id"] = dim["fighter_name"].map(slugify)

    if raw_fighters is not None and not raw_fighters.empty:
        fighters = raw_fighters.copy()
        fighters = ensure_columns(
            fighters,
            {
                "fighter_name": UNKNOWN,
                "nickname": "",
                "country": UNKNOWN,
                "stance": UNKNOWN,
                "height_cm": np.nan,
                "reach_cm": np.nan,
                "birth_date": pd.NaT,
            },
        )
        fighters["fighter_name"] = fighters["fighter_name"].map(clean_text)
        fighters["fighter_id"] = fighters["fighter_name"].map(slugify)
        fighters["birth_date"] = pd.to_datetime(fighters["birth_date"], errors="coerce")
        fighters = fighters.drop_duplicates(subset=["fighter_id"], keep="first")
        dim = dim.merge(
            fighters[
                [
                    "fighter_id",
                    "nickname",
                    "country",
                    "stance",
                    "height_cm",
                    "reach_cm",
                    "birth_date",
                ]
            ],
            on="fighter_id",
            how="left",
        )
    else:
        dim["nickname"] = ""
        dim["country"] = UNKNOWN
        dim["stance"] = UNKNOWN
        dim["height_cm"] = np.nan
        dim["reach_cm"] = np.nan
        dim["birth_date"] = pd.NaT

    dim["nickname"] = dim["nickname"].fillna("")
    dim["country"] = dim["country"].fillna(UNKNOWN).map(clean_text)
    dim["stance"] = dim["stance"].fillna(UNKNOWN).map(clean_text)
    dim["height_cm"] = pd.to_numeric(dim["height_cm"], errors="coerce")
    dim["reach_cm"] = pd.to_numeric(dim["reach_cm"], errors="coerce")
    dim = dim.sort_values("fighter_name").reset_index(drop=True)
    dim.insert(0, "fighter_key", range(1, len(dim) + 1))
    return dim


def build_dim_events(fights: pd.DataFrame) -> pd.DataFrame:
    dim = (
        fights[["event_name", "event_date", "event_type"]]
        .drop_duplicates()
        .sort_values(["event_date", "event_name"])
        .reset_index(drop=True)
    )
    dim["event_id"] = dim.apply(lambda row: stable_hash(row["event_name"], row["event_date"]), axis=1)
    dim["event_year"] = dim["event_date"].dt.year
    dim["event_month"] = dim["event_date"].dt.month
    dim.insert(0, "event_key", range(1, len(dim) + 1))
    return dim[
        [
            "event_key",
            "event_id",
            "event_name",
            "event_date",
            "event_year",
            "event_month",
            "event_type",
        ]
    ]


def build_dim_weight_classes(fights: pd.DataFrame) -> pd.DataFrame:
    dim = pd.DataFrame({"weight_class": sorted(fights["weight_class"].dropna().unique())})
    dim["gender"] = np.where(dim["weight_class"].str.startswith("Women's"), "Women", "Men")
    dim["upper_limit_lbs"] = dim["weight_class"].map(WEIGHT_CLASS_LIMITS_LBS)
    dim["upper_limit_kg"] = dim["upper_limit_lbs"].map(lambda value: round(value * 0.45359237, 1) if pd.notna(value) else np.nan)
    dim.insert(0, "weight_class_key", range(1, len(dim) + 1))
    return dim


def build_dim_methods(fights: pd.DataFrame) -> pd.DataFrame:
    dim = (
        fights[["method", "method_group"]]
        .drop_duplicates()
        .sort_values(["method_group", "method"])
        .reset_index(drop=True)
    )
    dim["method_id"] = dim["method"].map(slugify)
    dim["is_finish_method"] = dim["method_group"].isin(["KO/TKO", "Submission", "Disqualification"])
    dim.insert(0, "method_key", range(1, len(dim) + 1))
    return dim[["method_key", "method_id", "method", "method_group", "is_finish_method"]]


def build_dim_locations(fights: pd.DataFrame) -> pd.DataFrame:
    dim = (
        fights[["location", "city", "state_region", "country"]]
        .rename(columns={"location": "location_text"})
        .drop_duplicates()
        .sort_values(["country", "state_region", "city"])
        .reset_index(drop=True)
    )
    dim["location_id"] = dim.apply(lambda row: stable_hash(row["location_text"], row["city"], row["country"]), axis=1)
    dim["latitude"] = dim["country"].map(lambda country: COUNTRY_CENTROIDS.get(country, (np.nan, np.nan))[0])
    dim["longitude"] = dim["country"].map(lambda country: COUNTRY_CENTROIDS.get(country, (np.nan, np.nan))[1])
    dim.insert(0, "location_key", range(1, len(dim) + 1))
    return dim[
        [
            "location_key",
            "location_id",
            "location_text",
            "city",
            "state_region",
            "country",
            "latitude",
            "longitude",
        ]
    ]


def build_fact_fights(
    fights: pd.DataFrame,
    dim_fighters: pd.DataFrame,
    dim_events: pd.DataFrame,
    dim_weight_classes: pd.DataFrame,
    dim_methods: pd.DataFrame,
    dim_locations: pd.DataFrame,
) -> pd.DataFrame:
    fighter_map = dim_fighters.set_index("fighter_name")["fighter_key"].to_dict()
    event_map = dim_events.set_index(["event_name", "event_date"])["event_key"].to_dict()
    weight_map = dim_weight_classes.set_index("weight_class")["weight_class_key"].to_dict()
    method_map = dim_methods.set_index("method")["method_key"].to_dict()
    location_map = dim_locations.set_index("location_text")["location_key"].to_dict()

    fact = fights.copy()
    fact["event_key"] = fact.apply(lambda row: event_map[(row["event_name"], row["event_date"])], axis=1)
    fact["location_key"] = fact["location"].map(location_map)
    fact["weight_class_key"] = fact["weight_class"].map(weight_map)
    fact["method_key"] = fact["method"].map(method_map)
    fact["red_fighter_key"] = fact["red_fighter"].map(fighter_map)
    fact["blue_fighter_key"] = fact["blue_fighter"].map(fighter_map)
    fact["winner_fighter_key"] = np.where(
        fact["result"].eq("red_win"),
        fact["red_fighter_key"],
        np.where(fact["result"].eq("blue_win"), fact["blue_fighter_key"], np.nan),
    )
    fact["loser_fighter_key"] = np.where(
        fact["result"].eq("red_win"),
        fact["blue_fighter_key"],
        np.where(fact["result"].eq("blue_win"), fact["red_fighter_key"], np.nan),
    )

    columns = [
        "fight_id",
        "event_key",
        "location_key",
        "weight_class_key",
        "method_key",
        "red_fighter_key",
        "blue_fighter_key",
        "winner_fighter_key",
        "loser_fighter_key",
        "result",
        "is_title_fight",
        "is_finish",
        "is_ko",
        "is_submission",
        "is_decision",
        "finish_round",
        "finish_time_seconds",
        "elapsed_seconds",
        "scheduled_rounds",
        "scheduled_seconds",
        "red_sig_strikes_landed",
        "red_sig_strikes_attempted",
        "blue_sig_strikes_landed",
        "blue_sig_strikes_attempted",
        "red_takedowns_landed",
        "red_takedowns_attempted",
        "blue_takedowns_landed",
        "blue_takedowns_attempted",
        "red_control_seconds",
        "blue_control_seconds",
        "total_sig_strikes_landed",
        "total_sig_strikes_attempted",
        "total_takedowns_landed",
        "total_takedowns_attempted",
    ]
    return fact[columns]


def build_fighter_mart(fights: pd.DataFrame, fact: pd.DataFrame, dim_fighters: pd.DataFrame) -> pd.DataFrame:
    fighter_map = dim_fighters.set_index("fighter_name")["fighter_key"].to_dict()
    records: list[dict[str, object]] = []

    for row in fights.itertuples(index=False):
        fight_fact = fact.loc[fact["fight_id"].eq(row.fight_id)].iloc[0]
        roles = [
            (
                "red",
                row.red_fighter,
                row.blue_fighter,
                row.red_sig_strikes_landed,
                row.red_sig_strikes_attempted,
                row.red_takedowns_landed,
                row.red_takedowns_attempted,
                row.red_control_seconds,
            ),
            (
                "blue",
                row.blue_fighter,
                row.red_fighter,
                row.blue_sig_strikes_landed,
                row.blue_sig_strikes_attempted,
                row.blue_takedowns_landed,
                row.blue_takedowns_attempted,
                row.blue_control_seconds,
            ),
        ]
        for role, fighter, opponent, sig_landed, sig_attempted, td_landed, td_attempted, control_seconds in roles:
            is_winner = (role == "red" and row.result == "red_win") or (role == "blue" and row.result == "blue_win")
            is_loser = (role == "red" and row.result == "blue_win") or (role == "blue" and row.result == "red_win")
            elapsed_minutes = row.elapsed_seconds / 60 if row.elapsed_seconds else np.nan
            records.append(
                {
                    "fight_id": row.fight_id,
                    "event_key": fight_fact["event_key"],
                    "event_date": row.event_date,
                    "fighter_key": fighter_map.get(fighter),
                    "opponent_key": fighter_map.get(opponent),
                    "weight_class_key": fight_fact["weight_class_key"],
                    "method_key": fight_fact["method_key"],
                    "corner": role,
                    "is_winner": is_winner,
                    "is_loser": is_loser,
                    "is_draw_or_nc": row.result in {"draw", "no_contest"},
                    "is_title_fight": row.is_title_fight,
                    "is_finish_win": bool(is_winner and row.is_finish),
                    "is_ko_win": bool(is_winner and row.is_ko),
                    "is_submission_win": bool(is_winner and row.is_submission),
                    "is_decision_win": bool(is_winner and row.is_decision),
                    "sig_strikes_landed": sig_landed,
                    "sig_strikes_attempted": sig_attempted,
                    "takedowns_landed": td_landed,
                    "takedowns_attempted": td_attempted,
                    "control_seconds": control_seconds,
                    "fight_time_minutes": elapsed_minutes,
                    "sig_strikes_per_minute": sig_landed / elapsed_minutes if elapsed_minutes and pd.notna(sig_landed) else np.nan,
                    "takedown_accuracy": td_landed / td_attempted if pd.notna(td_attempted) and td_attempted > 0 else np.nan,
                }
            )

    return pd.DataFrame(records)


def transform(raw_fights: pd.DataFrame, raw_fighters: pd.DataFrame | None = None) -> dict[str, pd.DataFrame]:
    fights = prepare_fights(raw_fights)
    dim_fighters = build_dim_fighters(fights, raw_fighters)
    dim_events = build_dim_events(fights)
    dim_weight_classes = build_dim_weight_classes(fights)
    dim_methods = build_dim_methods(fights)
    dim_locations = build_dim_locations(fights)
    fact_fights = build_fact_fights(
        fights,
        dim_fighters,
        dim_events,
        dim_weight_classes,
        dim_methods,
        dim_locations,
    )
    mart_fighter_fight_results = build_fighter_mart(fights, fact_fights, dim_fighters)

    tables = {
        "dim_fighters": dim_fighters,
        "dim_events": dim_events,
        "dim_weight_classes": dim_weight_classes,
        "dim_methods": dim_methods,
        "dim_locations": dim_locations,
        "fact_fights": fact_fights,
        "mart_fighter_fight_results": mart_fighter_fight_results,
    }
    validate_model(tables)
    return tables


def validate_model(tables: dict[str, pd.DataFrame]) -> None:
    fact = tables["fact_fights"]
    if fact["fight_id"].duplicated().any():
        raise ValueError("Duplicate fight_id values found in fact_fights.")
    if fact[["event_key", "weight_class_key", "method_key", "red_fighter_key", "blue_fighter_key"]].isna().any().any():
        raise ValueError("Required foreign keys contain null values.")
    if (fact["elapsed_seconds"] > fact["scheduled_seconds"]).any():
        raise ValueError("Found fights where elapsed_seconds exceeds scheduled_seconds.")

    stat_pairs = [
        ("red_sig_strikes_landed", "red_sig_strikes_attempted"),
        ("blue_sig_strikes_landed", "blue_sig_strikes_attempted"),
        ("red_takedowns_landed", "red_takedowns_attempted"),
        ("blue_takedowns_landed", "blue_takedowns_attempted"),
    ]
    for landed, attempted in stat_pairs:
        invalid = fact[landed].notna() & fact[attempted].notna() & (fact[landed] > fact[attempted])
        if invalid.any():
            raise ValueError(f"Found {landed} greater than {attempted}.")


def write_processed_tables(tables: dict[str, pd.DataFrame], output_dir: Path = PATHS.processed) -> None:
    ensure_directories()
    output_dir.mkdir(parents=True, exist_ok=True)
    for table_name, frame in tables.items():
        frame.to_csv(output_dir / f"{table_name}.csv", index=False)
