from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import Iterable

import pandas as pd

from .config import PATHS, UFCSTATS_EVENTS_URL, ensure_directories


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"
)


def _optional_scraping_dependencies():
    try:
        import requests
        from bs4 import BeautifulSoup
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "UFCStats extraction requires optional scraping dependencies. "
            "Install them with: pip install -r requirements.txt"
        ) from exc
    return requests, BeautifulSoup


def fetch_html(url: str, destination: Path, force: bool = False, timeout: int = 30) -> str:
    """Fetch a page and cache it in the raw zone."""
    requests, _ = _optional_scraping_dependencies()
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and not force:
        return destination.read_text(encoding="utf-8")

    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
    response.raise_for_status()
    html = response.text
    destination.write_text(html, encoding="utf-8")
    return html


def extract_sample() -> dict[str, Path]:
    """Copy bundled sample data to the raw zone and return raw file paths."""
    ensure_directories()
    fights_path = PATHS.raw / "sample_fights.csv"
    fighters_path = PATHS.raw / "sample_fighters.csv"
    shutil.copy2(PATHS.sample / "sample_fights.csv", fights_path)
    shutil.copy2(PATHS.sample / "sample_fighters.csv", fighters_path)
    return {"fights": fights_path, "fighters": fighters_path}


def extract_csv(fights_csv: Path, fighters_csv: Path | None = None) -> dict[str, Path]:
    """Copy user-provided CSV files to the raw zone."""
    ensure_directories()
    fights_path = PATHS.raw / "fights.csv"
    shutil.copy2(fights_csv, fights_path)

    result = {"fights": fights_path}
    if fighters_csv:
        fighters_path = PATHS.raw / "fighters.csv"
        shutil.copy2(fighters_csv, fighters_path)
        result["fighters"] = fighters_path
    return result


def parse_event_index(html: str) -> pd.DataFrame:
    """Parse UFCStats completed event index into event metadata."""
    _, BeautifulSoup = _optional_scraping_dependencies()
    soup = BeautifulSoup(html, "lxml")
    rows: list[dict[str, str]] = []

    for row in soup.select("tr.b-statistics__table-row"):
        link = row.select_one("a.b-link")
        if not link:
            continue

        cells = [cell.get_text(" ", strip=True) for cell in row.select("td")]
        if len(cells) < 2:
            continue

        rows.append(
            {
                "event_name": link.get_text(" ", strip=True),
                "event_url": link.get("href", ""),
                "event_date": cells[0],
                "location": cells[1],
            }
        )

    return pd.DataFrame(rows).drop_duplicates()


def parse_fight_links(event_html: str, event_name: str, event_date: str, location: str) -> pd.DataFrame:
    """Parse fight detail links from a UFCStats event page."""
    _, BeautifulSoup = _optional_scraping_dependencies()
    soup = BeautifulSoup(event_html, "lxml")
    rows: list[dict[str, str]] = []

    for row in soup.select("tr[data-link]"):
        fight_url = row.get("data-link", "")
        if not fight_url:
            continue

        statuses = [p.get_text(" ", strip=True).upper() for p in row.select("td:nth-of-type(1) p")]
        fighters = [p.get_text(" ", strip=True) for p in row.select("td:nth-of-type(2) p")]
        knockdowns = _parse_two_value_cell(row, 3)
        strikes = _parse_two_attempt_cell(row, 4)
        takedowns = _parse_two_attempt_cell(row, 5)
        weight_class = row.select_one("td:nth-of-type(7) p")
        method = row.select_one("td:nth-of-type(8) p")
        finish_round = row.select_one("td:nth-of-type(9) p")
        finish_time = row.select_one("td:nth-of-type(10) p")

        winner = ""
        if len(statuses) >= 2 and len(fighters) >= 2:
            if statuses[0] == "W":
                winner = fighters[0]
            elif statuses[1] == "W":
                winner = fighters[1]

        rows.append(
            {
                "event_name": event_name,
                "event_date": event_date,
                "location": location,
                "fight_url": fight_url,
                "red_fighter": fighters[0] if len(fighters) > 0 else "",
                "blue_fighter": fighters[1] if len(fighters) > 1 else "",
                "winner": winner,
                "weight_class": weight_class.get_text(" ", strip=True) if weight_class else "",
                "method": method.get_text(" ", strip=True) if method else "",
                "finish_round": finish_round.get_text(" ", strip=True) if finish_round else "",
                "finish_time": finish_time.get_text(" ", strip=True) if finish_time else "",
                "scheduled_rounds": 5 if "title" in event_name.lower() else "",
                "is_title_fight": False,
                "red_knockdowns": knockdowns[0],
                "blue_knockdowns": knockdowns[1],
                "red_sig_strikes_landed": strikes[0][0],
                "red_sig_strikes_attempted": strikes[0][1],
                "blue_sig_strikes_landed": strikes[1][0],
                "blue_sig_strikes_attempted": strikes[1][1],
                "red_takedowns_landed": takedowns[0][0],
                "red_takedowns_attempted": takedowns[0][1],
                "blue_takedowns_landed": takedowns[1][0],
                "blue_takedowns_attempted": takedowns[1][1],
            }
        )

    return pd.DataFrame(rows)


def _parse_two_value_cell(row, cell_index: int) -> tuple[int | None, int | None]:
    values = [p.get_text(" ", strip=True) for p in row.select(f"td:nth-of-type({cell_index}) p")]
    parsed: list[int | None] = []
    for value in values[:2]:
        try:
            parsed.append(int(value))
        except ValueError:
            parsed.append(None)
    while len(parsed) < 2:
        parsed.append(None)
    return parsed[0], parsed[1]


def _parse_attempt_text(value: str) -> tuple[int | None, int | None]:
    text = value.lower().replace("of", " of ")
    match = re.search(r"(\d+)\s+of\s+(\d+)", text)
    if match:
        return int(match.group(1)), int(match.group(2))
    numbers = re.findall(r"\d+", text)
    if len(numbers) >= 2:
        return int(numbers[0]), int(numbers[1])
    if len(numbers) == 1:
        return int(numbers[0]), None
    return None, None


def _parse_two_attempt_cell(row, cell_index: int) -> tuple[tuple[int | None, int | None], tuple[int | None, int | None]]:
    values = [p.get_text(" ", strip=True) for p in row.select(f"td:nth-of-type({cell_index}) p")]
    parsed = [_parse_attempt_text(value) for value in values[:2]]
    while len(parsed) < 2:
        parsed.append((None, None))
    return parsed[0], parsed[1]


def _parse_detail_text_items(soup: BeautifulSoup) -> dict[str, str]:
    values: dict[str, str] = {}
    for item in soup.select(".b-fight-details__text-item"):
        text = item.get_text(" ", strip=True)
        if ":" not in text:
            continue
        key, value = text.split(":", 1)
        key = re.sub(r"\s+", "_", key.strip().lower())
        values[key] = value.strip()
    return values


def parse_fight_detail(html: str) -> dict[str, str]:
    """Parse core fight outcome fields from a UFCStats fight detail page."""
    _, BeautifulSoup = _optional_scraping_dependencies()
    soup = BeautifulSoup(html, "lxml")
    people = soup.select(".b-fight-details__person")
    fighters: list[dict[str, str]] = []

    for person in people[:2]:
        name = person.select_one(".b-fight-details__person-name")
        status = person.select_one(".b-fight-details__person-status")
        fighters.append(
            {
                "fighter": name.get_text(" ", strip=True) if name else "",
                "status": status.get_text(" ", strip=True).upper() if status else "",
            }
        )

    details = _parse_detail_text_items(soup)
    winner = ""
    for fighter in fighters:
        if fighter["status"] == "W":
            winner = fighter["fighter"]

    title = soup.select_one(".b-fight-details__fight-title")
    weight_class = title.get_text(" ", strip=True).replace(" Bout", "") if title else ""

    return {
        "red_fighter": fighters[0]["fighter"] if len(fighters) > 0 else "",
        "blue_fighter": fighters[1]["fighter"] if len(fighters) > 1 else "",
        "winner": winner,
        "weight_class": weight_class,
        "method": details.get("method", ""),
        "finish_round": details.get("round", ""),
        "finish_time": details.get("time", ""),
        "scheduled_rounds": details.get("time_format", ""),
    }


def extract_ufcstats(limit_events: int | None = None, force: bool = False) -> dict[str, Path]:
    """Extract event and fight metadata from UFCStats.

    UFCStats HTML can change, so this function stores both parsed CSVs and cached
    HTML. If detailed stat parsing fails, the cached pages still make the run
    auditable and debuggable.
    """
    ensure_directories()

    index_html = fetch_html(
        UFCSTATS_EVENTS_URL,
        PATHS.raw / "ufcstats" / "events_completed.html",
        force=force,
    )
    events = parse_event_index(index_html)
    if limit_events:
        events = events.head(limit_events)

    event_frames: list[pd.DataFrame] = []
    for event in events.itertuples(index=False):
        event_slug = re.sub(r"[^a-z0-9]+", "-", str(event.event_name).lower()).strip("-")
        html = fetch_html(
            event.event_url,
            PATHS.raw / "ufcstats" / "events" / f"{event_slug}.html",
            force=force,
        )
        event_frames.append(parse_fight_links(html, event.event_name, event.event_date, event.location))

    fights = pd.concat(event_frames, ignore_index=True) if event_frames else pd.DataFrame()
    events_path = PATHS.raw / "ufcstats_events.csv"
    fights_path = PATHS.raw / "ufcstats_fights.csv"
    events.to_csv(events_path, index=False)
    fights.to_csv(fights_path, index=False)
    return {"events": events_path, "fights": fights_path}


def read_raw_tables(paths: dict[str, Path]) -> tuple[pd.DataFrame, pd.DataFrame | None]:
    fights = pd.read_csv(paths["fights"])
    fighters = pd.read_csv(paths["fighters"]) if "fighters" in paths else None
    return fights, fighters


def available_sources() -> Iterable[str]:
    return ("sample", "csv", "ufcstats")
