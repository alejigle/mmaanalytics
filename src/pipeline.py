from __future__ import annotations

import argparse
from pathlib import Path

from .extract import extract_csv, extract_sample, extract_ufcstats, read_raw_tables
from .advanced_metrics import build_advanced_marts
from .current_context import build_current_context_marts
from .load import load_processed_to_duckdb
from .transform import transform, write_processed_tables


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the UFC analytics ETL pipeline.")
    parser.add_argument(
        "--source",
        choices=["sample", "csv", "ufcstats"],
        default="sample",
        help="Data source to extract from.",
    )
    parser.add_argument("--fights-csv", type=Path, help="Path to a user-provided fights CSV.")
    parser.add_argument("--fighters-csv", type=Path, help="Optional path to a fighters CSV.")
    parser.add_argument("--limit-events", type=int, help="Limit UFCStats extraction to the latest N events.")
    parser.add_argument("--force", action="store_true", help="Force refresh cached UFCStats HTML.")
    parser.add_argument("--skip-advanced-marts", action="store_true", help="Skip advanced marts and interview metrics.")
    parser.add_argument("--skip-current-marts", action="store_true", help="Skip active roster, recency and data freshness marts.")
    parser.add_argument("--skip-load", action="store_true", help="Only write processed CSVs, skip DuckDB load.")
    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.source == "sample":
        raw_paths = extract_sample()
    elif args.source == "csv":
        if not args.fights_csv:
            raise SystemExit("--fights-csv is required when --source csv is used.")
        raw_paths = extract_csv(args.fights_csv, args.fighters_csv)
    else:
        raw_paths = extract_ufcstats(limit_events=args.limit_events, force=args.force)

    raw_fights, raw_fighters = read_raw_tables(raw_paths)
    tables = transform(raw_fights, raw_fighters)

    if not args.skip_advanced_marts:
        tables.update(build_advanced_marts(tables))

    if not args.skip_current_marts:
        tables.update(build_current_context_marts(tables, source=args.source))

    write_processed_tables(tables)

    warehouse_path = None
    if not args.skip_load:
        warehouse_path = load_processed_to_duckdb()

    print("ETL completed successfully.")
    print(f"Fights processed: {len(tables['fact_fights'])}")
    print(f"Fighters processed: {len(tables['dim_fighters'])}")
    print("Processed tables: data/processed")
    if warehouse_path:
        print(f"Warehouse: {warehouse_path}")


if __name__ == "__main__":
    main()
