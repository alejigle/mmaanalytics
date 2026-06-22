from pathlib import Path

import pandas as pd

from src.transform import transform


ROOT = Path(__file__).resolve().parents[1]


def test_sample_transform_builds_expected_tables():
    fights = pd.read_csv(ROOT / "data" / "sample" / "sample_fights.csv")
    fighters = pd.read_csv(ROOT / "data" / "sample" / "sample_fighters.csv")

    tables = transform(fights, fighters)

    assert set(tables) == {
        "dim_fighters",
        "dim_events",
        "dim_weight_classes",
        "dim_methods",
        "dim_locations",
        "fact_fights",
        "mart_fighter_fight_results",
    }
    assert len(tables["fact_fights"]) == len(fights)
    assert len(tables["mart_fighter_fight_results"]) == len(fights) * 2
    assert tables["fact_fights"]["fight_id"].is_unique


def test_sample_transform_derives_finish_flags():
    fights = pd.read_csv(ROOT / "data" / "sample" / "sample_fights.csv")
    fighters = pd.read_csv(ROOT / "data" / "sample" / "sample_fighters.csv")

    fact = transform(fights, fighters)["fact_fights"]

    assert fact["is_finish"].sum() >= 1
    assert fact["is_ko"].sum() >= 1
    assert fact["is_submission"].sum() >= 1
