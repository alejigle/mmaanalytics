from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import pandas as pd

from .config import PATHS


REPORTS_DIR = PATHS.root / "reports"


@dataclass
class QualityCheck:
    name: str
    passed: bool
    detail: str
    severity: str = "error"


def load_processed_table(name: str, processed_dir: Path = PATHS.processed) -> pd.DataFrame:
    return pd.read_csv(processed_dir / f"{name}.csv")


def _check(name: str, func: Callable[[], tuple[bool, str]], severity: str = "error") -> QualityCheck:
    try:
        passed, detail = func()
    except Exception as exc:
        return QualityCheck(name=name, passed=False, detail=str(exc), severity=severity)
    return QualityCheck(name=name, passed=bool(passed), detail=str(detail), severity=severity)


def run_quality_checks(processed_dir: Path = PATHS.processed) -> list[QualityCheck]:
    fact = load_processed_table("fact_fights", processed_dir)
    fighters = load_processed_table("dim_fighters", processed_dir)
    events = load_processed_table("dim_events", processed_dir)
    weights = load_processed_table("dim_weight_classes", processed_dir)
    methods = load_processed_table("dim_methods", processed_dir)
    locations = load_processed_table("dim_locations", processed_dir)
    mart = load_processed_table("mart_fighter_fight_results", processed_dir)

    checks = [
        _check(
            "fact_fights has unique fight_id",
            lambda: (
                not fact["fight_id"].duplicated().any(),
                f"duplicate fight_id rows: {int(fact['fight_id'].duplicated().sum())}",
            ),
        ),
        _check(
            "fact_fights required foreign keys are not null",
            lambda: (
                not fact[["event_key", "location_key", "weight_class_key", "method_key", "red_fighter_key", "blue_fighter_key"]]
                .isna()
                .any()
                .any(),
                "required FK nulls checked",
            ),
        ),
        _check(
            "mart grain is two rows per fight",
            lambda: (
                len(mart) == len(fact) * 2,
                f"mart rows: {len(mart)}, expected: {len(fact) * 2}",
            ),
        ),
        _check(
            "elapsed time does not exceed scheduled time",
            lambda: (
                not (fact["elapsed_seconds"] > fact["scheduled_seconds"]).any(),
                f"violations: {int((fact['elapsed_seconds'] > fact['scheduled_seconds']).sum())}",
            ),
        ),
        _check(
            "strikes landed do not exceed attempts",
            lambda: (
                not (
                    (fact["red_sig_strikes_landed"] > fact["red_sig_strikes_attempted"])
                    | (fact["blue_sig_strikes_landed"] > fact["blue_sig_strikes_attempted"])
                ).any(),
                "red/blue significant strike pairs checked",
            ),
        ),
        _check(
            "takedowns landed do not exceed attempts",
            lambda: (
                not (
                    (fact["red_takedowns_landed"] > fact["red_takedowns_attempted"])
                    | (fact["blue_takedowns_landed"] > fact["blue_takedowns_attempted"])
                ).any(),
                "red/blue takedown pairs checked",
            ),
        ),
        _check(
            "dimension keys are unique",
            lambda: (
                fighters["fighter_key"].is_unique
                and events["event_key"].is_unique
                and weights["weight_class_key"].is_unique
                and methods["method_key"].is_unique
                and locations["location_key"].is_unique,
                "fighter/event/weight/method/location keys checked",
            ),
        ),
        _check(
            "event dates parse successfully",
            lambda: (
                pd.to_datetime(events["event_date"], errors="coerce").notna().all(),
                f"event date nulls: {int(pd.to_datetime(events['event_date'], errors='coerce').isna().sum())}",
            ),
        ),
        _check(
            "country coverage is acceptable",
            lambda: (
                (fighters["country"].fillna("Unknown").eq("Unknown").mean() <= 0.35),
                f"unknown fighter country rate: {fighters['country'].fillna('Unknown').eq('Unknown').mean():.1%}",
            ),
            severity="warning",
        ),
    ]

    return checks


def missingness_summary(processed_dir: Path = PATHS.processed) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for path in sorted(processed_dir.glob("*.csv")):
        frame = pd.read_csv(path)
        for column in frame.columns:
            rows.append(
                {
                    "table": path.stem,
                    "column": column,
                    "missing_rows": int(frame[column].isna().sum()),
                    "missing_rate": float(frame[column].isna().mean()),
                }
            )
    return pd.DataFrame(rows)


def write_quality_report(
    checks: list[QualityCheck],
    processed_dir: Path = PATHS.processed,
    reports_dir: Path = REPORTS_DIR,
) -> tuple[Path, Path]:
    reports_dir.mkdir(parents=True, exist_ok=True)
    missingness = missingness_summary(processed_dir)
    md_path = reports_dir / "data_quality_report.md"
    json_path = reports_dir / "data_quality_report.json"

    status = "PASS" if all(check.passed or check.severity == "warning" for check in checks) else "FAIL"
    lines = [
        "# Data Quality Report",
        "",
        f"Overall status: **{status}**",
        "",
        "## Checks",
        "",
        "| Check | Severity | Status | Detail |",
        "|---|---|---:|---|",
    ]
    for check in checks:
        check_status = "PASS" if check.passed else "FAIL"
        lines.append(f"| {check.name} | {check.severity} | {check_status} | {check.detail} |")

    top_missing = missingness.sort_values("missing_rate", ascending=False).head(20)
    lines.extend(
        [
            "",
            "## Highest Missingness",
            "",
            "| Table | Column | Missing Rows | Missing Rate |",
            "|---|---|---:|---:|",
        ]
    )
    for row in top_missing.itertuples(index=False):
        lines.append(f"| {row.table} | {row.column} | {row.missing_rows} | {row.missing_rate:.1%} |")

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    json_path.write_text(
        json.dumps([check.__dict__ for check in checks], indent=2),
        encoding="utf-8",
    )
    return md_path, json_path


def main() -> None:
    checks = run_quality_checks()
    md_path, json_path = write_quality_report(checks)
    print(f"Wrote {md_path}")
    print(f"Wrote {json_path}")
    failed = [check for check in checks if not check.passed and check.severity == "error"]
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
