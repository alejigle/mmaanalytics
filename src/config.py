from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
ROUND_SECONDS = 300
UFCSTATS_EVENTS_URL = "http://ufcstats.com/statistics/events/completed?page=all"


@dataclass(frozen=True)
class ProjectPaths:
    root: Path = ROOT_DIR
    data: Path = ROOT_DIR / "data"
    raw: Path = ROOT_DIR / "data" / "raw"
    interim: Path = ROOT_DIR / "data" / "interim"
    processed: Path = ROOT_DIR / "data" / "processed"
    warehouse: Path = ROOT_DIR / "data" / "warehouse"
    enrichment: Path = ROOT_DIR / "data" / "enrichment"
    sample: Path = ROOT_DIR / "data" / "sample"
    warehouse_file: Path = ROOT_DIR / "data" / "warehouse" / "ufc_analytics.duckdb"


PATHS = ProjectPaths()


WEIGHT_CLASS_LIMITS_LBS = {
    "Strawweight": 115,
    "Women's Strawweight": 115,
    "Flyweight": 125,
    "Women's Flyweight": 125,
    "Bantamweight": 135,
    "Women's Bantamweight": 135,
    "Featherweight": 145,
    "Women's Featherweight": 145,
    "Lightweight": 155,
    "Welterweight": 170,
    "Middleweight": 185,
    "Light Heavyweight": 205,
    "Heavyweight": 265,
    "Catch Weight": None,
    "Open Weight": None,
    "Unknown": None,
}


METHOD_GROUPS = {
    "KO/TKO": ("ko", "tko", "technical knockout", "knockout"),
    "Submission": ("submission", "sub"),
    "Decision": ("decision",),
    "Disqualification": ("dq", "disqualification"),
    "No Contest": ("no contest", "nc"),
    "Other": (),
}


COUNTRY_CENTROIDS = {
    "Australia": (-25.2744, 133.7751),
    "Brazil": (-14.2350, -51.9253),
    "Canada": (56.1304, -106.3468),
    "Cuba": (21.5218, -77.7812),
    "France": (46.2276, 2.2137),
    "Ireland": (53.4129, -8.2439),
    "New Zealand": (-40.9006, 174.8860),
    "Nigeria": (9.0820, 8.6753),
    "Russia": (61.5240, 105.3188),
    "United Arab Emirates": (23.4241, 53.8478),
    "United Kingdom": (55.3781, -3.4360),
    "United States": (37.0902, -95.7129),
}


def ensure_directories() -> None:
    for directory in (
        PATHS.raw,
        PATHS.interim,
        PATHS.processed,
        PATHS.warehouse,
        PATHS.enrichment,
    ):
        directory.mkdir(parents=True, exist_ok=True)
