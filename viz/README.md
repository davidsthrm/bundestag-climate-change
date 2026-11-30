# Visualisation app

Exploratory Astro page over the pipeline outputs (speeches, temperature, Google Trends), published as part
of the project page (see `docs/context/dashboard.md`). It reads only the committed tables
`results/2_data_understanding/tables/07_*.csv`; climate relevance is the provisional step-2 filter.

```bash
python src/07_dashboard_tables.py   # from repo root, needs steps 2, 4, 5; refreshes the 07_*.csv tables
cd viz
npm ci
npm run dev                         # http://localhost:4321/bundestag-climate-change/viz/
npm run build                       # static site in viz/dist/
```
