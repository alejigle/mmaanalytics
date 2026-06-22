from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .config import PATHS


def build_pre_fight_features(
    mart_path: Path = PATHS.processed / "mart_fighter_fight_results.csv",
    output_path: Path = PATHS.processed / "ml_prefight_features.csv",
) -> pd.DataFrame:
    """Create leakage-safe rolling features using only prior fights."""
    mart = pd.read_csv(mart_path, parse_dates=["event_date"])
    mart = mart.sort_values(["fighter_key", "event_date", "fight_id"]).copy()

    mart["win"] = mart["is_winner"].astype(int)
    mart["finish_win"] = mart["is_finish_win"].astype(int)
    mart["ko_win"] = mart["is_ko_win"].astype(int)
    mart["submission_win"] = mart["is_submission_win"].astype(int)

    grouped = mart.groupby("fighter_key", group_keys=False)
    mart["prior_fights"] = grouped.cumcount()
    mart["prior_wins"] = grouped["win"].transform(lambda series: series.cumsum().shift(fill_value=0))
    mart["prior_finish_wins"] = grouped["finish_win"].transform(lambda series: series.cumsum().shift(fill_value=0))
    mart["prior_ko_wins"] = grouped["ko_win"].transform(lambda series: series.cumsum().shift(fill_value=0))
    mart["prior_submission_wins"] = grouped["submission_win"].transform(lambda series: series.cumsum().shift(fill_value=0))
    mart["prior_sig_strikes_landed"] = grouped["sig_strikes_landed"].transform(lambda series: series.cumsum().shift(fill_value=0))
    mart["prior_fight_minutes"] = grouped["fight_time_minutes"].transform(lambda series: series.cumsum().shift(fill_value=0))

    mart["prior_win_rate"] = np.where(mart["prior_fights"] > 0, mart["prior_wins"] / mart["prior_fights"], np.nan)
    mart["prior_finish_rate"] = np.where(mart["prior_wins"] > 0, mart["prior_finish_wins"] / mart["prior_wins"], np.nan)
    mart["prior_ko_rate"] = np.where(mart["prior_wins"] > 0, mart["prior_ko_wins"] / mart["prior_wins"], np.nan)
    mart["prior_submission_rate"] = np.where(
        mart["prior_wins"] > 0,
        mart["prior_submission_wins"] / mart["prior_wins"],
        np.nan,
    )
    mart["prior_sig_strikes_per_minute"] = np.where(
        mart["prior_fight_minutes"] > 0,
        mart["prior_sig_strikes_landed"] / mart["prior_fight_minutes"],
        np.nan,
    )

    features = mart[
        [
            "fight_id",
            "event_date",
            "fighter_key",
            "opponent_key",
            "weight_class_key",
            "is_title_fight",
            "is_winner",
            "is_finish_win",
            "is_ko_win",
            "is_submission_win",
            "prior_fights",
            "prior_win_rate",
            "prior_finish_rate",
            "prior_ko_rate",
            "prior_submission_rate",
            "prior_sig_strikes_per_minute",
        ]
    ].copy()

    features.to_csv(output_path, index=False)
    return features


if __name__ == "__main__":
    output = build_pre_fight_features()
    print(f"Wrote {len(output)} rows to {PATHS.processed / 'ml_prefight_features.csv'}")
