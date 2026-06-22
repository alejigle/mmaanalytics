# Geography Enrichment

## Current Implementation

The project includes `data/enrichment/country_coordinates.csv` and uses country centroids to populate `dim_locations.latitude` and `dim_locations.longitude`.

## Analytical Uses

- Map UFC event locations.
- Compare hosting markets vs fighter-origin markets.
- Rank countries by wins, finish wins and title fight wins.
- Build Power BI map and choropleth visuals.

## Production Enhancements

- Add ISO-2 and ISO-3 country codes.
- Add city-level coordinates for event venues.
- Separate fighter nationality, birthplace and training gym country.
- Add regional groupings.

## Caution

Country centroids are useful for portfolio maps but not precise venue geocoding. For production, use city-level geocoding or a curated venue table.
