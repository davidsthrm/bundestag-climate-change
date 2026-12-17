# Plan: presentation_fd.md

Second version of the talk deck. `presentation_fd.md` is a copy of `presentation_ds.md`; the original and its
figures in `slides/img/` stay unchanged.

## Goals
1. Every chart gets axes and axis titles, so the audience can read what is shown.
2. The H1 slide (April 2022 smoothed) is shown twice; between the two copies, a full-screen slide with the
   Google Doodle for Earth Day (22 April 2022) as a *possible* explanation of the Trends spike
   (spike week 17–24 Apr 2022, README "Known caveats").

## Done (rendered and checked slide by slide on 17 Dec 2026)
- `slides/presentation_fd.md`, 24 slides, and `slides/presentation_fd.pdf`:
  - Hot days (slide 3): y axis 0–25 with grid lines, title "Heiße Tage pro Jahr", x title "Jahr".
  - Month tiles (slide 4): month names Jan–Dez above the tiles, "Jahr" above the year column, colour scale −3 to +3 °C.
  - Share per year (slide 5), five series (slide 9, round ticks per row and units in the titles), Trends spike
    (slides 14 and 16): figures from `img/fd/` with axes and axis titles.
  - Macro-F1 (slide 12): axis line and title.
  - H1 effects (slides 14 and 16): scale −0.25 to 1 with title; H2 effects (slide 17): scale −0.25 to 0.75 with title.
  - Heat deaths (slide 19): y axes 0–15,000 deaths and 0–2 %, titles with units.
  - Stance per party (slide 21): x axis 0–100 % with title.
  - Pro share (slide 22): figure as in the original (font fallback only), axis titles in HTML.
  - Slide 15 (new): Doodle frame Kilimanjaro 1986 / 2020, caption "Mögliche Erklärung"; slide 16 (new): H1 slide again.
  - Progress bar recomputed for 24 slides.
- `slides/make_figures_fd.py`: writes the figures into `slides/img/fd/`, reuses the helpers of `make_figures.py`.
  Checked: `share` is a fraction (0 to 0.045), the ×100 for % is right.
- Font: SVGs embedded as `<img>` cannot use the page fonts. Without IBM Plex Sans installed they rendered in a
  serif font; the fd figures now carry a sans-serif fallback. The original figures in `img/` still have this issue.
- Doodle image and source in `slides/img/photos/SOURCES.md`.

## Open
1. The Doodle locations (Kilimanjaro, Greenland, Great Barrier Reef, Harz) are confirmed by press reports; whether
   clicking the Doodle led to a search for "Klimawandel" is not. The slide says so in its credit line.
2. `fig_pro_share.svg` cannot be redrawn here: `panel_monthly.csv` on this machine has no stance columns
   (`llm_pro`, `llm_windows`), and no script in the repo writes them.
3. Review by the other team member (PR).
