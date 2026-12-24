# Dashboard

Project page: https://davidsthrm.github.io/bundestag-climate-change/ (#31). A helper for the data,
not the deployment chapter (see [decisions.md](decisions.md)).

## What runs where
| Part | Local (`python web/server.py`, http://localhost:8000) | Project page (GitHub Pages) |
|---|---|---|
| Overview (`index.html`: the project for readers who do not know it), results, board (`web/static/`) | yes, files via `/repo/...` | yes, files copied next to the pages |
| Hub (`hub.html`: pipeline status, tiles) | yes | no (a working tool) |
| Slides (`slides.html`, `slides/`) | yes | no (the talk stays off the public page) |
| Board | `gh` CLI on the server, shows GitHub usernames | GitHub REST API from the browser, no usernames, 60 requests per hour per IP |
| Climate explorer (`viz/`) | `npm run dev` in `viz/` | `/viz/` |
| Speech explorer (`explorer.html`) | yes (needs `data/interim/`) | no |
| Pipeline file status, `annotation/` files | yes | no |

`const SITE = null;` in `web/static/common.js` switches the pages: `web/build_site.py` replaces it
with the repo and commit, which turns on static mode.

## Style
Page chrome (font, background, text colours, top bar, footer) follows the portfolio style of one of the
authors: Figtree (self-hosted, OFL in `web/static/figtree-OFL.txt`), paper and olive. Data colours stay the
Streifen tokens of `config/design.yaml`, so pages and figures match. The numbers in the overview text
(`web/static/index.html`) are copied from the `results/` READMEs; update them together.

## Data
The explorer and the hub tiles read only the committed tables `results/2_data_understanding/tables/07_*.csv`
(columns in [data.md](data.md#dashboard-tables)). After a change in steps 2, 4, 4b, 4c or 5:

```bash
python src/06_merge.py              # monthly panel, read by step 7 (#8)
python src/07_dashboard_tables.py   # about 1-2 min, needs data/interim and data/processed
```

then commit the changed `07_*.csv`.

## Run and preview
```bash
cd viz && npm ci && npm run dev     # http://localhost:4321/bundestag-climate-change/viz/
npm run build                       # viz/dist/
cd .. && python web/build_site.py --out _site/bundestag-climate-change --viz viz/dist
python -m http.server 8001 --directory _site   # http://localhost:8001/bundestag-climate-change/
```

`web/build_site.py` stops with an error if a file from `data/` or `annotation/`, a CSV with a `text`
column or EM-DAT event rows (`DisNo.`) would be published.

## Publishing
- `.github/workflows/pages.yml` builds and deploys on every push to `main` (or by hand: Actions → Pages → Run).
  Nothing built is committed (`_site/`, `viz/dist/` are ignored).
- One-time setting by the repo owner: Settings → Pages → Source "GitHub Actions".
- The `github-pages` environment only deploys from `main`; a run started on another branch fails at deploy.
