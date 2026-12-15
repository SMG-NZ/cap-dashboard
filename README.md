# Adventure Park kitchen dashboard

A kitchen iPad page showing Christchurch Adventure Park lift status, trail status, fire danger and a wind-hold risk traffic light.

- `index.html` is the page. Wind-hold gust limits are at the top of its script (placeholders for now).
- `scripts/fetch_park.py` reads the park's public status pages.
- `.github/workflows/update-park.yml` runs it every 15 minutes and saves `data/park.json`.
- Weather comes from the free Open-Meteo forecast, fetched by the page itself.
