from __future__ import annotations

from pathlib import Path

from .config import PATHS, ensure_directories


TABLES = [
    "dim_fighters",
    "dim_events",
    "dim_weight_classes",
    "dim_methods",
    "dim_locations",
    "fact_fights",
    "mart_fighter_fight_results",
]


def discover_processed_tables(processed_dir: Path = PATHS.processed) -> list[str]:
    discovered = sorted(path.stem for path in processed_dir.glob("*.csv"))
    preferred_order = [table for table in TABLES if table in discovered]
    extras = [table for table in discovered if table not in preferred_order]
    return preferred_order + extras


def load_processed_to_duckdb(
    processed_dir: Path = PATHS.processed,
    warehouse_file: Path = PATHS.warehouse_file,
) -> Path:
    try:
        import duckdb
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "DuckDB load requires the duckdb package. Install it with: pip install -r requirements.txt"
        ) from exc

    ensure_directories()
    warehouse_file.parent.mkdir(parents=True, exist_ok=True)

    with duckdb.connect(str(warehouse_file)) as con:
        for table in discover_processed_tables(processed_dir):
            csv_path = (processed_dir / f"{table}.csv").as_posix()
            con.execute(
                f"""
                CREATE OR REPLACE TABLE {table} AS
                SELECT * FROM read_csv_auto('{csv_path}', HEADER = TRUE);
                """
            )
        create_analytics_views(con)

    return warehouse_file


def create_analytics_views(con: duckdb.DuckDBPyConnection) -> None:
    con.execute(
        """
        CREATE OR REPLACE VIEW vw_fighter_summary AS
        SELECT
            f.fighter_key,
            f.fighter_name,
            f.country,
            COUNT(*) AS fights,
            SUM(CASE WHEN m.is_winner THEN 1 ELSE 0 END) AS wins,
            SUM(CASE WHEN m.is_loser THEN 1 ELSE 0 END) AS losses,
            AVG(CASE WHEN NOT m.is_draw_or_nc THEN CASE WHEN m.is_winner THEN 1 ELSE 0 END END) AS win_rate,
            AVG(CASE WHEN m.is_winner THEN CASE WHEN m.is_finish_win THEN 1 ELSE 0 END END) AS finish_rate_per_win,
            AVG(m.sig_strikes_per_minute) AS sig_strikes_per_minute,
            SUM(m.takedowns_landed) / NULLIF(SUM(m.takedowns_attempted), 0) AS takedown_accuracy,
            SUM(CASE WHEN m.is_title_fight AND m.is_winner THEN 1 ELSE 0 END)
                / NULLIF(SUM(CASE WHEN m.is_title_fight THEN 1 ELSE 0 END), 0) AS title_fight_success_rate
        FROM mart_fighter_fight_results m
        JOIN dim_fighters f ON m.fighter_key = f.fighter_key
        GROUP BY f.fighter_key, f.fighter_name, f.country;
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW vw_weight_class_summary AS
        SELECT
            wc.weight_class,
            wc.gender,
            COUNT(*) AS fights,
            AVG(CASE WHEN ff.is_finish THEN 1 ELSE 0 END) AS finish_rate,
            AVG(CASE WHEN ff.is_ko THEN 1 ELSE 0 END) AS knockout_rate,
            AVG(CASE WHEN ff.is_submission THEN 1 ELSE 0 END) AS submission_rate,
            AVG(ff.elapsed_seconds) / 60.0 AS avg_fight_minutes
        FROM fact_fights ff
        JOIN dim_weight_classes wc ON ff.weight_class_key = wc.weight_class_key
        GROUP BY wc.weight_class, wc.gender;
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW vw_event_summary AS
        SELECT
            e.event_key,
            e.event_name,
            e.event_date,
            l.location_text,
            COUNT(*) AS fights,
            SUM(CASE WHEN ff.is_finish THEN 1 ELSE 0 END) AS finishes,
            SUM(CASE WHEN ff.is_ko THEN 1 ELSE 0 END) AS knockouts,
            SUM(CASE WHEN ff.is_submission THEN 1 ELSE 0 END) AS submissions,
            AVG(ff.elapsed_seconds) / 60.0 AS avg_fight_minutes
        FROM fact_fights ff
        JOIN dim_events e ON ff.event_key = e.event_key
        JOIN dim_locations l ON ff.location_key = l.location_key
        GROUP BY e.event_key, e.event_name, e.event_date, l.location_text;
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW vw_yearly_trends AS
        SELECT
            e.event_year,
            COUNT(DISTINCT e.event_key) AS events,
            COUNT(*) AS fights,
            AVG(CASE WHEN ff.is_finish THEN 1 ELSE 0 END) AS finish_rate,
            AVG(CASE WHEN ff.is_ko THEN 1 ELSE 0 END) AS knockout_rate,
            AVG(CASE WHEN ff.is_submission THEN 1 ELSE 0 END) AS submission_rate,
            AVG(ff.elapsed_seconds) / 60.0 AS avg_fight_minutes
        FROM fact_fights ff
        JOIN dim_events e ON ff.event_key = e.event_key
        GROUP BY e.event_year;
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW vw_title_defenses AS
        WITH title_fights AS (
            SELECT
                ff.fight_id,
                e.event_date,
                wc.weight_class,
                ff.winner_fighter_key,
                LAG(ff.winner_fighter_key) OVER (
                    PARTITION BY wc.weight_class
                    ORDER BY e.event_date, ff.fight_id
                ) AS previous_champion_key
            FROM fact_fights ff
            JOIN dim_events e ON ff.event_key = e.event_key
            JOIN dim_weight_classes wc ON ff.weight_class_key = wc.weight_class_key
            WHERE ff.is_title_fight
              AND ff.winner_fighter_key IS NOT NULL
        )
        SELECT
            tf.*,
            CASE WHEN winner_fighter_key = previous_champion_key THEN 1 ELSE 0 END AS is_title_defense
        FROM title_fights tf;
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW vw_executive_kpis AS
        SELECT
            COUNT(*) AS total_fights,
            COUNT(DISTINCT event_key) AS total_events,
            AVG(CASE WHEN is_finish THEN 1 ELSE 0 END) AS finish_rate,
            AVG(CASE WHEN is_ko THEN 1 ELSE 0 END) AS knockout_rate,
            AVG(CASE WHEN is_submission THEN 1 ELSE 0 END) AS submission_rate,
            AVG(elapsed_seconds) / 60.0 AS avg_fight_minutes,
            SUM(CASE WHEN is_title_fight THEN 1 ELSE 0 END) AS title_fights
        FROM fact_fights;
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW vw_powerbi_export AS
        SELECT
            ff.fight_id,
            e.event_name,
            e.event_date,
            e.event_year,
            wc.weight_class,
            wc.gender,
            dm.method_group,
            l.country AS event_country,
            ff.is_title_fight,
            ff.is_finish,
            ff.is_ko,
            ff.is_submission,
            ff.is_decision,
            ff.elapsed_seconds / 60.0 AS fight_minutes
        FROM fact_fights ff
        JOIN dim_events e ON ff.event_key = e.event_key
        JOIN dim_weight_classes wc ON ff.weight_class_key = wc.weight_class_key
        JOIN dim_methods dm ON ff.method_key = dm.method_key
        JOIN dim_locations l ON ff.location_key = l.location_key;
        """
    )
