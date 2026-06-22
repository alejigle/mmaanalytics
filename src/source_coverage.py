from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import PATHS


REPORTS_DIR = PATHS.root / "reports"
CURRENT_DIR = PATHS.data / "current"


def build_source_coverage_report() -> Path:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Source Coverage Report",
        "",
        "This report separates analytical history, ESPN current/recent coverage and sample/demo data.",
        "",
        "## Processed Warehouse Tables",
        "",
        "| Table | Rows |",
        "|---|---:|",
    ]

    for path in sorted(PATHS.processed.glob("*.csv")):
        frame = pd.read_csv(path)
        lines.append(f"| {path.stem} | {len(frame):,} |")

    lines.extend(
        [
            "",
            "## ESPN UFC Coverage",
            "",
            "| Year | Events | Fights |",
            "|---:|---:|---:|",
        ]
    )
    coverage_path = CURRENT_DIR / "espn_ufc_coverage.csv"
    if coverage_path.exists():
        coverage = pd.read_csv(coverage_path)
        for row in coverage.itertuples(index=False):
            lines.append(f"| {int(row.event_year)} | {int(row.events):,} | {int(row.fights):,} |")
        lines.append("")
        lines.append(f"Total ESPN events: **{int(coverage['events'].sum()):,}**")
        lines.append(f"Total ESPN fights: **{int(coverage['fights'].sum()):,}**")
    else:
        lines.append("| n/a | 0 | 0 |")

    analytics_path = CURRENT_DIR / "espn_ufc_analytics_fights.csv"
    if analytics_path.exists():
        analytics = pd.read_csv(analytics_path)
        analytics["event_datetime"] = pd.to_datetime(analytics["event_date"], errors="coerce", utc=True)
        completed = analytics[analytics["is_completed"].astype(str).str.lower().eq("true")]
        lines.extend(
            [
                "",
                "## ESPN Snapshot Freshness",
                "",
                f"- Coverage start: **{analytics['event_datetime'].min().date().isoformat()}**",
                f"- Coverage through: **{analytics['event_datetime'].max().date().isoformat()}**",
                f"- Latest completed event date: **{completed['event_datetime'].max().date().isoformat() if not completed.empty else 'n/a'}**",
                f"- Analytics rows available to the site: **{len(analytics):,}**",
            ]
        )

    lines.extend(
        [
            "",
            "## ESPN Generated Tables",
            "",
            "| Table | Rows |",
            "|---|---:|",
        ]
    )
    for path in sorted(CURRENT_DIR.glob("espn_ufc_*.csv")):
        frame = pd.read_csv(path)
        lines.append(f"| {path.stem} | {len(frame):,} |")

    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "- `data/processed` is the dimensional analytics warehouse. With `--source sample`, it uses an expanded 100-fight demo dataset with 20 fights per modeled division.",
            "- `data/current` contains ESPN UFC historical/current/upcoming event-card coverage. It demonstrates handling a larger layer than the demo warehouse.",
            "- For deep historical fight statistics, import a full UFCStats/Kaggle CSV with `--source csv` or resolve UFCStats browser challenge manually/exported data.",
            "- The site intentionally displays ESPN coverage in the interactive analytics view and keeps the warehouse sample labeled as the deep-stats prototype.",
        ]
    )

    output = REPORTS_DIR / "source_coverage_report.md"
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output


if __name__ == "__main__":
    path = build_source_coverage_report()
    print(f"Wrote {path}")
