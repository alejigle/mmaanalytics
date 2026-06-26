from __future__ import annotations

import asyncio
import json
import math
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse


ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_DATA_FILE = ROOT_DIR / "frontend" / "public" / "data.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def data_file_from_env() -> Path:
    configured = os.getenv("UFC_API_DATA_FILE")
    if configured:
        return Path(configured).expanduser().resolve()
    return DEFAULT_DATA_FILE


def public_path(path: Path) -> str:
    try:
        return path.relative_to(ROOT_DIR).as_posix()
    except ValueError:
        return path.name


class AnalyticsStore:
    """Small in-memory store that reloads the public data mart when it changes."""

    def __init__(self, data_file: Path) -> None:
        self.data_file = data_file
        self._payload: dict[str, Any] | None = None
        self._mtime_ns: int | None = None
        self._size: int | None = None
        self._loaded_at: str | None = None

    @property
    def version(self) -> str:
        if self._mtime_ns is None or self._size is None:
            return "not-loaded"
        return f"{self._mtime_ns}:{self._size}"

    def load(self, force: bool = False) -> dict[str, Any]:
        if not self.data_file.exists():
            raise HTTPException(
                status_code=503,
                detail=f"Data file not found: {self.data_file}",
            )

        stat = self.data_file.stat()
        should_reload = (
            force
            or self._payload is None
            or self._mtime_ns != stat.st_mtime_ns
            or self._size != stat.st_size
        )

        if should_reload:
            self._payload = json.loads(self.data_file.read_text(encoding="utf-8"))
            self._mtime_ns = stat.st_mtime_ns
            self._size = stat.st_size
            self._loaded_at = utc_now()

        return self._payload

    def api_meta(self) -> dict[str, Any]:
        self.load()
        return {
            "service": "mma-analytics-custom-api",
            "data_file": public_path(self.data_file),
            "loaded_at": self._loaded_at,
            "version": self.version,
            "live_updates": "sse:/api/live",
        }

    def project_payload(self) -> dict[str, Any]:
        payload = dict(self.load())
        payload["_api"] = self.api_meta()
        return payload

    def summary(self) -> dict[str, Any]:
        payload = self.load()
        summary = payload.get("summary", {})
        espn_summary = payload.get("espn", {}).get("summary", {})
        return {
            "service": "mma-analytics-custom-api",
            "loaded_at": self._loaded_at,
            "version": self.version,
            "summary": summary,
            "espn_summary": espn_summary,
            "counts": {
                "fights": len(payload.get("fights", [])),
                "fighter_profiles": len(payload.get("fighterProfiles", [])),
                "active_watchlist": len(payload.get("activeFighters", [])),
                "events": len(payload.get("events", [])),
                "countries": len(payload.get("countries", [])),
            },
        }


store = AnalyticsStore(data_file_from_env())

app = FastAPI(
    title="MMA Analytics Custom API",
    description="Portfolio API layer for UFC/MMA analytics data, live reloads and dashboard delivery.",
    version="1.0.0",
)

cors_origins = [
    origin.strip()
    for origin in os.getenv(
        "UFC_API_CORS_ORIGINS",
        "http://localhost:5173,http://localhost:5174,http://127.0.0.1:5173,http://127.0.0.1:5174",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def filter_fights(
    fights: list[dict[str, Any]],
    year: int | None = None,
    weight_class: str | None = None,
    method_group: str | None = None,
    country: str | None = None,
) -> list[dict[str, Any]]:
    rows = fights
    if year is not None:
        rows = [row for row in rows if row.get("event_year") == year]
    if weight_class:
        rows = [row for row in rows if row.get("weight_class") == weight_class]
    if method_group:
        rows = [row for row in rows if row.get("method_group") == method_group]
    if country:
        rows = [row for row in rows if row.get("event_country") == country]
    return rows


def find_profile(name: str) -> dict[str, Any] | None:
    normalized = name.casefold().strip()
    for profile in store.load().get("fighterProfiles", []):
        if str(profile.get("fighter_name", "")).casefold().strip() == normalized:
            return profile
    return None


def matchup_probability(profile_a: dict[str, Any], profile_b: dict[str, Any]) -> float:
    score_a = float(profile_a.get("matchup_score") or 0)
    score_b = float(profile_b.get("matchup_score") or 0)
    raw = 1 / (1 + math.exp(-5 * (score_a - score_b)))
    return clamp(raw, 0.08, 0.92)


def sse_event(event: str, data: dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=True)}\n\n"


@app.get("/")
def root() -> dict[str, Any]:
    return {
        "service": "MMA Analytics Custom API",
        "docs": "/docs",
        "health": "/api/health",
        "project_data": "/api/project-data",
        "live_stream": "/api/live",
    }


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"ok": True, **store.summary()}


@app.get("/api/project-data")
def project_data() -> dict[str, Any]:
    return store.project_payload()


@app.get("/api/summary")
def summary() -> dict[str, Any]:
    return store.summary()


@app.get("/api/fights")
def fights(
    year: int | None = None,
    weight_class: str | None = None,
    method_group: str | None = None,
    country: str | None = None,
    limit: int = Query(500, ge=1, le=10000),
    offset: int = Query(0, ge=0),
) -> dict[str, Any]:
    payload = store.load()
    rows = filter_fights(payload.get("fights", []), year, weight_class, method_group, country)
    return {
        "total": len(rows),
        "limit": limit,
        "offset": offset,
        "rows": rows[offset : offset + limit],
    }


@app.get("/api/fighters/active")
def active_fighters(limit: int = Query(50, ge=1, le=100)) -> dict[str, Any]:
    payload = store.load()
    rows = payload.get("fighterProfiles") or payload.get("activeFighters", [])
    return {"total": len(rows), "rows": rows[:limit]}


@app.get("/api/fighters/profiles")
def fighter_profiles(limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0)) -> dict[str, Any]:
    rows = store.load().get("fighterProfiles", [])
    return {"total": len(rows), "limit": limit, "offset": offset, "rows": rows[offset : offset + limit]}


@app.get("/api/matchup")
def matchup(fighter_a: str, fighter_b: str) -> dict[str, Any]:
    profile_a = find_profile(fighter_a)
    profile_b = find_profile(fighter_b)
    if not profile_a or not profile_b:
        missing = [name for name, profile in [(fighter_a, profile_a), (fighter_b, profile_b)] if not profile]
        raise HTTPException(status_code=404, detail=f"Fighter profile not found: {', '.join(missing)}")

    probability_a = matchup_probability(profile_a, profile_b)
    return {
        "fighter_a": profile_a,
        "fighter_b": profile_b,
        "probability_a": round(probability_a, 4),
        "probability_b": round(1 - probability_a, 4),
        "model_note": "Portfolio heuristic using win rate, recency, experience, style and matchup_score fields.",
    }


@app.get("/api/espn/current-card")
def current_card() -> dict[str, Any]:
    espn = store.load().get("espn", {})
    events = espn.get("events", [])
    upcoming = [event for event in events if event.get("status") != "Final"]
    current_event = upcoming[0] if upcoming else (events[-1] if events else {})
    fights_for_event = [
        fight for fight in espn.get("fights", []) if fight.get("event_id") == current_event.get("event_id")
    ]
    return {"event": current_event, "fights": fights_for_event, "coverage": espn.get("coverage", {})}


@app.get("/api/deep-stats/methods-by-division")
def methods_by_division() -> dict[str, Any]:
    payload = store.load()
    return {
        "rows": payload.get("deepMethodByDivision", []),
        "mix": payload.get("deepMethodMix", []),
        "note": "Deep stats are modeled separately from broad ESPN schedule coverage.",
    }


@app.post("/api/refresh")
def refresh(run_export: bool = False) -> dict[str, Any]:
    if run_export:
        if os.getenv("UFC_API_ALLOW_EXPORT") != "1":
            raise HTTPException(
                status_code=403,
                detail="Set UFC_API_ALLOW_EXPORT=1 to let the API run python -m src.export_site_data.",
            )
        result = subprocess.run(
            [sys.executable, "-m", "src.export_site_data"],
            cwd=ROOT_DIR,
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )
        if result.returncode != 0:
            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Data export failed.",
                    "stdout": result.stdout[-2000:],
                    "stderr": result.stderr[-2000:],
                },
            )
    store.load(force=True)
    return {"reloaded": True, "run_export": run_export, **store.summary()}


@app.get("/api/live")
async def live(interval: int = Query(3, ge=1, le=30)) -> StreamingResponse:
    async def stream():
        last_version: str | None = None
        while True:
            try:
                store.load()
                if store.version != last_version:
                    last_version = store.version
                    yield sse_event("project-data", store.summary())
                else:
                    yield f": heartbeat {utc_now()}\n\n"
            except Exception as exc:  # pragma: no cover - defensive SSE reporting
                yield sse_event("error", {"message": str(exc), "at": utc_now()})
            await asyncio.sleep(interval)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
