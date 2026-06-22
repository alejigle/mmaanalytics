# Power BI Page Wireframes

## Page 1: Executive Overview

- Top KPI row: Total Fights, Events, Finish Rate, KO Rate, Submission Rate, Avg Fight Time.
- Data freshness strip: Latest Event Date, Days Since Latest Event, Data Freshness Label.
- Left: Time series for fights and finish rate by year.
- Center: Method mix stacked bar.
- Right: Top Dominance Score table.
- Bottom: Weight class treemap and event action ranking.

## Page 2: Fighter Analysis

- Slicer: Fighter, Weight Class, Year.
- Toggle: Active fighters only.
- Cards: Fights, Win Rate, Finish Rate per Win, Title Fight Success Rate.
- Radar: striking, grappling, finish, win, recent form.
- Table: fight history from `mart_fighter_fight_results`.
- Scatter: Win Rate vs Finish Rate, size by fights.
- Active watchlist: `mart_active_fighters` by current relevance score.

## Page 3: Weight Class Analysis

- Heatmap: weight class vs method group.
- Bar: KO Rate and Submission Rate by division.
- Line: division activity by year.
- Matrix: gender, weight class and action index.

## Page 4: Event Analytics

- Ranking: events by finishes and event action score.
- Scatter: fights vs finish rate.
- Sankey: weight class -> method group -> result.
- Table: title fights, fastest finishes, average fight duration.

## Page 5: Geographic Analysis

- Map: event locations using `dim_locations`.
- Choropleth: fighter country wins and title wins using `mart_country_metrics`.
- Country profile tooltip: fighters, appearances, wins, title success.

## Page 6: Historical Trends

- Time series: fights, events and title fights by year.
- Moving averages: finish rate and average fight time.
- Area chart: method mix over time.
- Decomposition tree: finish rate by weight class, country and method.
- Freshness card: latest event date, days since latest event and refresh status.

## Optional Page 7: Data Quality and Source Coverage

- KPI cards: total rows checked, issue count, warning count.
- Source coverage table: ESPN layer vs deep stats layer vs sample/demo layer.
- Text box: explain why method-of-victory analytics come from the warehouse deep-stat layer.
