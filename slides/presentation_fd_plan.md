# Plan: presentation_fd.md

Second version of the talk deck. `presentation_fd.md` is a copy of `presentation_ds.md`; the original and its
figures in `slides/img/` stay unchanged.

## Goals
1. Every chart gets axes and axis titles, so the audience can read what is shown.
2. The H1 slide (April 2022 smoothed) is shown twice; between the two copies, a full-screen slide with the
   Google Doodle for Earth Day (22 April 2022) as a *possible* explanation of the Trends spike
   (spike week 17–24 Apr 2022, README "Known caveats").

## Done (not yet rendered or checked)
- `slides/presentation_fd.md`: copy with these changes
  - Hot days (slide 3): y axis 0–25 with grid lines, title "Heiße Tage pro Jahr", x title "Jahr".
  - Month tiles (slide 4): month names Jan–Dez above the tiles, "Jahr" above the year column, colour scale −3 to +3 °C.
  - Share per year (slide 5), five series (slide 9), Trends spike (slides 14 and 16), pro share (slide 22):
    figures from `img/fd/`, with axes and axis titles.
  - Macro-F1 (slide 12): axis line and title.
  - H1 effects (slides 14 and 16): scale −0.25 to 1 with title; H2 effects (slide 17): scale −0.25 to 0.75 with title.
  - Heat deaths (slide 19): y axes 0–15,000 deaths and 0–2 %, titles with units.
  - Stance per party (slide 21): x axis 0–100 % with title.
  - Slide 15 (new): Doodle full screen, caption "Mögliche Erklärung"; slide 16 (new): H1 slide again.
- `slides/make_figures_fd.py`: draws the four figures with axes into `slides/img/fd/`; reuses the helpers of
  `make_figures.py` without changing it.

## Open
1. Run `python slides/make_figures_fd.py`, check its printed min / max: `share` is assumed to be a fraction
   (×100 for %); if it is already in %, drop the factor in `series_rows()`.
2. Save the Doodle as `slides/img/photos/doodle_earth_day_2022.png` (source: doodles.google, "Earth Day 2022")
   and add it to `slides/img/photos/SOURCES.md`.
3. Check whether clicking the Doodle led to a search for "Klimawandel"; with a source, the caption may say more,
   without one it stays "Mögliche Erklärung".
4. Render (`npx @marp-team/marp-cli --html slides/presentation_fd.md -o slides/presentation_fd.pdf`) and check
   every slide: axis labels must not overlap bars, credits or stats; adjust the pixel positions.
5. Progress bar: both H1 slides show the same position (63.6 %); decide whether to recompute `--p` for 24 slides.
6. Commit on `feat/slides`, push, PR for review.

## Blocker on 17 Dec 2026
The tmpfs quota for `/tmp` (6.36 GB per user) was full, so Claude Code could not run shell commands.
Fix: restart Claude Code with `CLAUDE_CODE_TMPDIR=~/.cache/claude-tmp`, or reboot (empties `/tmp`).
