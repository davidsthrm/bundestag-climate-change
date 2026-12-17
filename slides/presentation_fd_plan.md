# Plan: presentation_fd.md

Second version of the talk deck. `presentation_fd.md` is a copy of `presentation_ds.md`; the original and its
figures in `slides/img/` stay unchanged.

## Goals
1. Every chart gets axes and axis titles, so the audience can read what is shown.
2. The H1 slide (April 2022 smoothed) is shown twice; between the two copies, a full-screen slide with the
   Google Doodle for Earth Day (22 April 2022) as a *possible* explanation of the Trends spike
   (spike week 17–24 Apr 2022, README "Known caveats").

## Done (rendered and checked slide by slide on 17 Dec 2026)
- `slides/presentation_fd.md`, 25 slides plus 1 backup, and `slides/presentation_fd.pdf`:
  - Hot days (slide 3): y axis 0–25 with grid lines, title "Heiße Tage pro Jahr", x title "Jahr".
  - Month tiles (slide 4): month names Jan–Dez above the tiles, "Jahr" above the year column, colour scale −3 to +3 °C.
  - Share per year (slide 5), five series (slide 9, round ticks per row and units in the titles), Trends spike
    (slides 14 and 16): figures from `img/fd/` with axes and axis titles.
  - Slide 8: one line that H1 and H2 must hold in all 12 robustness checks (list in the backup).
  - Macro-F1 (slide 12): axis line and title.
  - H1 effects (slides 14 and 16): scale −0.25 to 1 with title.
  - Slide 15 (new): Doodle frame Kilimanjaro 1986 / 2020, caption "Mögliche Erklärung"; slide 16 (new): H1 slide again.
  - Slides 17 and 20: party colours instead of stance colours (CDU/CSU black, AfD blue, GRÜNE green).
  - Heat deaths (slide 18): y axes 0–15,000 deaths and 0–2 %, titles with units.
  - H2 (slide 19, right after the heat-deaths slide, before the quotes): the four single effects (temperature DE / world, disasters
    DE / rest of world) as dots with 95 % intervals, main model filled, April 2022 smoothed as hollow dot below;
    values from `09_robustness.csv` on `main` (variants `main` and `spike_interpolated`, y = share). Scale −0.4 to 0.6.
  - H3 (slide 21): title answers H3 ("trennt vor allem die Parteien, Regierung und Opposition kaum"); left two
    answer blocks in contra shares (parties: AfD 75 %, all others at most 5 %; government vs. opposition: 3 % vs.
    18 %, within a party CDU/CSU 4 → 10 %, SPD and GRÜNE unchanged; from `10_stance_shares.csv`) instead of the big
    75.4 %; Cramér's V and p values only in the credit line; stance bars per party
    unchanged, with x axis 0–100 % and title.
  - Pro share (slide 22): party colours, all parties but AfD faded, all parties in purple, legend on the slide;
    recoloured copy of the original figure (no stance data here to redraw it).
  - Slide 25 (new): closing slide "Falls noch Fragen offen geblieben sind, stellen Sie diese gerne."
  - Backup slide 26: the 12 robustness variants with H1 / H2 verdicts (share of climate sentences, from
    `results/5_evaluation/tables/09_robustness.csv` on `main`: H1 5 of 12, H2 6 of 12); rows with the April spike
    smoothed or dropped are shaded.
  - Backup slide 27: the robustness figure `img/09_robustness.png` (H1 Trends effect and H2 German temperature effect
    per variant, 95 % intervals, hollow = rule not met). Its labels are in English.
  - Backup slide 28: model formula of the effect on slides 14, 16 and 19 (OLS on detrended, deseasonalised
    z-scores, lags 0–3, effect = sum of the lag coefficients, Newey-West; H1 and H2 predictor sets), from
    `src/08_timeseries.py`.
  - Headings shortened to at most two lines, no semicolons.
  - Doodle as a popup: slide 15 is slide 14 with a dimmed backdrop and the Doodle card on top, slide 16 is slide 14
    again; both use `_paginate: hold`, so the arrow keys show and hide the popup while the page number stays 14.
    Visible page numbers after that are two lower than the slide index (H2 is page 17).
  - Limitations (slide 24) and outlook (slide 25), three points each; page number moved to bottom right;
    progress bar counts visible pages (23).
  - Progress bar recomputed (the closing and backup slides have none).
  - Last render check: slide 8 spacing, slides 17, 20 (quotes), 25 and 26 seen; slides 19 (new H2 chart), 22
    (recolouring) and backup 27 not yet seen rendered.
- `slides/make_figures_fd.py`: writes the figures into `slides/img/fd/`, reuses the helpers of `make_figures.py`.
  Checked: `share` is a fraction (0 to 0.045), the ×100 for % is right.
- Font: SVGs embedded as `<img>` cannot use the page fonts. Without IBM Plex Sans installed they rendered in a
  serif font; the fd figures now carry a sans-serif fallback. The original figures in `img/` still have this issue.
- Doodle image and source in `slides/img/photos/SOURCES.md`.

## Open
- Conclusion slide (24) still says H3 "gestützt". After slide 21 it may be more accurate as "gestützt für Parteien,
  Regierung/Opposition nur über die AfD"; this changes an agreed verdict, so decide together.
0. `results/5_evaluation/tables/09_robustness.csv` on `feat/slides` is the older version; the slides use the
   re-run table on `main`. Merging `main` into `feat/slides` would align them.
1. The Doodle locations (Kilimanjaro, Greenland, Great Barrier Reef, Harz) are confirmed by press reports; whether
   clicking the Doodle led to a search for "Klimawandel" is not. The slide says so in its credit line.
2. `fig_pro_share.svg` cannot be redrawn here: `panel_monthly.csv` on this machine has no stance columns
   (`llm_pro`, `llm_windows`), and no script in the repo writes them.
3. Review by the other team member (PR).
