# ESPN UFC Historical/Current Feed

## Purpose

UFCStats is better for deep fight statistics, but ESPN is useful for broad historical, current and upcoming context:

- Event coverage by year from 1993 through 2026.
- Upcoming event schedule.
- Current fight card.
- Fighter records shown in the event card.
- Venue, broadcast and event status.
- Country flags from ESPN athlete metadata.

## Endpoint

The project uses ESPN's UFC scoreboard endpoint:

`https://site.api.espn.com/apis/site/v2/sports/mma/ufc/scoreboard`

This endpoint returns the UFC league calendar and event cards. The `dates` parameter can be used with year values such as `1993`, `2024`, `2025` and `2026`.

## Script

```powershell
python -m src.espn_ufc --years 1993 1994 1995 1996 1997 1998 1999 2000 2001 2002 2003 2004 2005 2006 2007 2008 2009 2010 2011 2012 2013 2014 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 2025 2026
python -m src.export_site_data
```

or:

```powershell
.\scripts\update_espn_current.ps1
```

## Generated Files

- `data/raw/espn_ufc_scoreboard.json`
- `data/current/espn_ufc_calendar.csv`
- `data/current/espn_ufc_events.csv`
- `data/current/espn_ufc_fights.csv`
- `data/current/espn_ufc_competitors.csv`
- `data/current/espn_ufc_coverage.csv`
- `data/current/espn_ufc_analytics_fights.csv`
- `data/current/espn_ufc_fighter_activity.csv`

Current snapshot size:

- 891 ESPN UFC events.
- 9,267 ESPN UFC fights/card bouts.
- 3,095 ESPN athlete records.
- 34 seasons covered from 1993 through 2026.

## Modeling Decision

ESPN data is modeled as a broad schedule/results layer, not as the deep `fact_fights` statistics table. This avoids mixing ESPN card metadata with UFCStats fight statistics. The portfolio page can display both:

- Deep analytical model from `data/processed`.
- Broad historical/current/upcoming coverage from `data/current`.
- Active-fighter recency enrichment from `espn_ufc_fighter_activity.csv`.
- Featured active-fighter comparison profiles built from ESPN activity plus a curated ranked/high-visibility fighter priority list.

Important limitation: ESPN scoreboard status identifies results such as `Final` or `Scheduled`, but this endpoint does not expose full method-of-victory metrics such as KO, submission, round time, significant strikes or takedowns. Those remain part of the UFCStats/CSV warehouse layer.

## Production Notes

- Cache raw JSON for auditability.
- Refresh ESPN data before demos or interviews.
- Do not depend on ESPN HTML scraping when the JSON endpoint is available.
- If endpoint shape changes, isolate fixes in `src/espn_ufc.py`.
