# Source Coverage Report

This report separates analytical history, ESPN current/recent coverage and sample/demo data.

## Processed Warehouse Tables

| Table | Rows |
|---|---:|
| dim_events | 100 |
| dim_fighter_status | 50 |
| dim_fighters | 50 |
| dim_locations | 6 |
| dim_methods | 3 |
| dim_weight_classes | 5 |
| fact_fights | 100 |
| mart_active_fighters | 10 |
| mart_country_metrics | 16 |
| mart_data_freshness | 1 |
| mart_event_metrics | 100 |
| mart_fighter_career_metrics | 50 |
| mart_fighter_current_form | 50 |
| mart_fighter_fight_results | 200 |
| mart_historical_trends | 6 |
| mart_recent_fights | 35 |
| mart_title_defenses | 10 |
| mart_weight_class_metrics | 5 |
| ml_prefight_features | 200 |

## ESPN UFC Coverage

| Year | Events | Fights |
|---:|---:|---:|
| 1993 | 1 | 8 |
| 1994 | 3 | 31 |
| 1995 | 4 | 40 |
| 1996 | 5 | 43 |
| 1997 | 5 | 41 |
| 1998 | 3 | 25 |
| 1999 | 6 | 44 |
| 2000 | 6 | 43 |
| 2001 | 5 | 40 |
| 2002 | 7 | 53 |
| 2003 | 5 | 41 |
| 2004 | 6 | 39 |
| 2005 | 10 | 80 |
| 2006 | 18 | 158 |
| 2007 | 19 | 171 |
| 2008 | 20 | 201 |
| 2009 | 20 | 215 |
| 2010 | 24 | 253 |
| 2011 | 27 | 301 |
| 2012 | 31 | 345 |
| 2013 | 34 | 386 |
| 2014 | 46 | 503 |
| 2015 | 41 | 473 |
| 2016 | 41 | 493 |
| 2017 | 48 | 499 |
| 2018 | 50 | 529 |
| 2019 | 52 | 565 |
| 2020 | 53 | 506 |
| 2021 | 57 | 563 |
| 2022 | 56 | 563 |
| 2023 | 57 | 573 |
| 2024 | 52 | 566 |
| 2025 | 52 | 571 |
| 2026 | 27 | 305 |

Total ESPN events: **891**
Total ESPN fights: **9,267**

## ESPN Snapshot Freshness

- Coverage start: **1993-11-13**
- Coverage through: **2026-09-05**
- Latest completed event date: **2026-06-15**
- Analytics rows available to the site: **9,267**

## ESPN Generated Tables

| Table | Rows |
|---|---:|
| espn_ufc_analytics_fights | 9,267 |
| espn_ufc_calendar | 891 |
| espn_ufc_competitors | 18,532 |
| espn_ufc_coverage | 34 |
| espn_ufc_events | 891 |
| espn_ufc_fighter_activity | 3,082 |
| espn_ufc_fights | 9,267 |

## Interpretation

- `data/processed` is the dimensional analytics warehouse. With `--source sample`, it uses an expanded 100-fight demo dataset with 20 fights per modeled division.
- `data/current` contains ESPN UFC historical/current/upcoming event-card coverage. It demonstrates handling a larger layer than the demo warehouse.
- For deep historical fight statistics, import a full UFCStats/Kaggle CSV with `--source csv` or resolve UFCStats browser challenge manually/exported data.
- The site intentionally displays ESPN coverage in the interactive analytics view and keeps the warehouse sample labeled as the deep-stats prototype.
