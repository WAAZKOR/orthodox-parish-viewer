# Orthodox Parish Viewer

An interactive map of Orthodox Christian parishes across North America,
showing drivetime accessibility: how far you can travel from any parish in
15, 30, 60, or 90 minutes, by jurisdiction.

- **Live map:** https://waazkor.github.io/orthodox-parish-viewer/
- Click any parish for its address, phone, website, and personal drivetime rings
- Filter by jurisdiction; toggle the any-parish coverage layer

## Credits

Built by **Chris Korsikas** — [Third Way Geospatial](mailto:ckorsikas@gmail.com).

Parish data used with gratitude to the **Assembly of Canonical Orthodox
Bishops of the United States of America** (public directory, snapshot
October 2026, with corrections). This project is independent and not
affiliated with, sponsored by, or endorsed by the Assembly.

## Data sources

- Parish data: the public directories of the Assembly of Canonical Orthodox
  Bishops jurisdictions (snapshot October 2026, with corrections)
- Routing/isochrones: openrouteservice on local OSM extracts
- Basemap: OpenFreeMap / OpenStreetMap contributors
- Country boundaries: Natural Earth

## Architecture

Static site: MapLibre GL + PMTiles archives, per-parish GeoJSON isochrones,
built from a PostGIS database by tippecanoe and served via GitHub Pages.
Data pipeline and rebuild automation live in `build.sh` / `rebuild_all.sh`.
