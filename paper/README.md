# Paper

LaTeX source of the paper (8–10 pages, English, structured by CRISP-DM; page budget and dates in
[docs/context/paper.md](../docs/context/paper.md)). Layout adapted from the DHBW Ravensburg
template for academic papers (MIT licence, [LICENSE](LICENSE)).

## Build
- Open `main.tex`; compile with pdflatex and **biber** (not bibtex), e.g. `latexmk -pdf main.tex`.
- Names of the authors, the lecturer and the place are not committed: copy
  `config/private.example.tex` to `config/private.tex` and fill it in. Without it the title page
  shows placeholders.

## Files
- `config/config.tex`: title, type of work, module, dates, language, which lists are printed.
- `config/gliederung.tex`: chapter order; one file per chapter in `chapter/`.
- `config/ergebnisse.tex`: key numbers as macros, values from the `results/<phase>/README.md` files.
- `pages/`: title page, lists, declarations (layout, do not edit).
- `images/`: figures; generated ones are copied from `results/<phase>/figures/`.
- `literatur.bib`: sources (APA 7, cite with `\parencite`, `\textcite`, `\vgl`).
