# Decisions

Purpose: every agreed decision, one bullet each, with the issue or PR where it was agreed.
`#N` = issue or pull request N of this repository (`gh issue view N` / `gh pr view N`).
New entries only after both team members agreed in an issue or PR (see `CLAUDE.md`).

## Research question and hypotheses
Full text: [dev.md, "Research question" and "Hypotheses"](../dev.md#research-question).
The README is the single source; the bullets below are a short form.

- Hypotheses H1, H1b, H2, H3 and the success criteria are fixed before looking at results (#2, PR #19).
- Research question asks whether attention follows the physical climate signal or public
  attention; the German signal is not named there, H2 tests it (PR #19).
- Extension: party comparison incl. stance (pro climate action / neutral / contra) (#2).
- Physical signal = global temperature anomaly (GISTEMP) + global EM-DAT climate disasters.
  German anomaly (DWD) only in H2 and the robustness checks (#2).
- H1: short-term parliamentary attention follows public attention (Google Trends) more closely
  than the physical signal; trend and seasonality removed first; two attention measures,
  (a) mentions and (b) main topic (#2).
- H1b (tone over time) is exploratory; only if the stance criteria are met; overall and within
  parties, quarterly if party-months are too sparse (#2, PR #19).
- H2: German vs. global temperature anomaly, German vs. non-German disasters from the same EM-DAT
  data, no extra source; may stay descriptive (most months have 0 German events); hand-picked
  event study (~10 events) optional and descriptive only (#2, PR #19).
- H3: stance differs between parties and between government and opposition; tested with three
  methods (#2).

## Second goal: protocol analyser
- Moved to after the exam, with the other items in [extensions.md](extensions.md) (#53).
- The speech explorer and the protocol analyser (#23) become one speech analyzer on Pages: every
  climate passage with party, date, matched keywords and the stance from all three methods
  (lexicon and TF-IDF as variants of method 1) next to the gold label, filterable by party, period
  and method disagreement. All methods write predictions with the same columns
  (`window_id, method, label`), one file per method in `data/processed/predictions/`, which the
  analyzer reads (PR #36); analysing a new protocol runs locally with one command (#33).
- The conditions below still hold: it comes last and is dropped first if time gets tight (#33).
- Next to answering the research question, we build a protocol analyser: input one plenary
  protocol (XML or session number); the pipeline runs on it (convert, relevance filter, stance);
  the output shows whether climate was a topic and how much, which speakers and parties, and
  the stance per window with its text (PR #20).
- Condition: it comes last and never delays the paper; it is dropped first if time gets tight
  (PR #20).
- It is the deployment chapter, if we keep it; the `viz/` app is only a helper for understanding
  the data (PR #20).
- The dashboard (climate explorer `viz/`, board, project hub) is published as the project page on
  GitHub Pages from the aggregate tables in `results/`; it stays a helper, not the deployment (#31).
- Needs the relevance filter (#5) and the best stance method (#9–#13) first.

## Work split and plan (#33)
- Chain A (#8 → #12 → #11 → H3 → #14: panel, time series, LLM) and chain B (#5 → #32 → #6 → #7 →
  #9, #10 → #13: gold set, classic methods, evaluation) have one owner each, recorded as the
  assignees of the issues. The final product (#23, results page, #15, #16) is built together (#33).
- Gold set: 200 windows, both annotators label all of them, κ on all of them (#6, #7); done by
  7 Dec, because chain A depends on it (#11, H3) (#33).
- LLM for #11: an open model on the NVIDIA Spark, chosen by chain A by 7 Dec (#33).
- Embeddings for #10 run locally on an Apple M4 Pro with 24 GB unified memory instead of the
  Spark; the choice of embedding model is bounded by that compute (PR #44).
- One hub, two modes: every page exists once; Pages shows everything legal to publish, anything
  that needs `data/` runs locally; the local hub also serves the climate explorer (#33).
- One monthly aggregation: `06_merge.py` builds the panel, `07_dashboard_tables.py` reads it (#33).
- Timeline: results frozen 12 Dec, paper final 14 Dec, dry run 15 Dec, submission 16 Dec, talk
  18 Dec; dates in [paper.md](paper.md#dates-2026) (#33).
- Merging: after approval either team member may merge a PR, usually the reviewer (PR #38).

## Success criteria
Full text: [dev.md, "Success criteria"](../dev.md#success-criteria).

- Gold set: Cohen's κ ≥ 0.6 between both annotators; if lower, revise the guideline once,
  re-annotate, report both values (#2).
- Stance: best method macro-F1 ≥ 0.6 and above the lexicon baseline, with bootstrap confidence
  intervals; for H1b, pro and contra each need F1 ≥ 0.5 (#2).
- H1 test: series detrended and deseasonalized; regression attention ~ Trends + temperature +
  disasters with lags, standardized coefficients, Newey-West standard errors; supported if the
  Trends coefficient is significant and larger than the physical-signal coefficients (#2), the
  difference tested with a Wald test (PR #19).
- Granger test checks temporal order only, not causation (PR #19).
- Months without sittings are left out of the regression, not set to 0; for the Granger test the
  first month after each recess is dropped too (PR #19).
- H2: same model with German vs. global predictors (#2).
- H1 / H2 count as supported only if the result holds in the robustness checks (#2, #14).

## Data
- Period: 2004-01 (start of Google Trends) to today, monthly; `start_date` / `end_date` in
  `config/settings.yaml` (PR #1).
- Speeches: PoliCorp-GermaParl2-PLUS (15th–20th Bundestag, ends 18 Mar 2025) is the main corpus,
  incl. its party mapping (PR #1).
- Speeches of the 21st Bundestag come from the official Bundestag Open Data XML and are converted
  into PoliCorp's format (same fields, sentence-level `text_raw`, party names mapped to PoliCorp
  labels), then merged. The converter is validated on 20th-Bundestag sessions present in both
  sources (PR #1). Check for overlap/gaps at the boundary (no link, predates the rule).
- Interjections are excluded from the analysis (PR #1, #3).
- Temperature anomalies are relative to 1991–2020, per calendar month, both DE and global (PR #1).
- Public attention: main series is the Google Trends *search term* Klimawandel, because the
  climate-change topics are 0 in Germany from 2017 to 2020 (PR #1).
- EM-DAT disasters: subgroups climatological, hydrological, meteorological; no geophysical
  events (#2, #17).
- The lecturer confirmed that additional structured sources are welcome (e.g. Trends,
  temperature, social-media or news statistics) (PR #20).

## Units of analysis
Table: [dev.md, "Units of analysis"](../dev.md#units-of-analysis). Values in
`config/settings.yaml`.

- Attention (a) = sentence: share of climate-relevant sentences among all sentences per month
  (`attention_unit`) (#3).
- Main topic (b) = speech with ≥ 20 % relevant sentences (`main_topic_threshold`, #3) and ≥ 2
  relevant sentences (`main_topic_min_hits`, PR #18); kept after the relevance check (PR #37).
- Stance = window: hit sentence ± 2 sentences, same speech, overlaps merged (`stance_unit`,
  `stance_context_window`) (#3).
- Windows longer than 7 sentences (`stance_max_window`) are split into chunks of (nearly) equal
  length, larger first (9 → 5 + 4, not 7 + 2) (PR #18).
- The window is labelled as a whole: a neutral hit sentence with clearly contra context is
  contra (#3).
- If a window contains both positions, the speaker's own position decides (PR #18).
- Stance windows are also the unit for H1b (#3).

## Relevance filter (#5)
Details and numbers: [methods.md](methods.md#relevance-5); terms in `config/keywords_de.yaml`.

- Sentence-level keyword match: lowercased text, "CO 2"/"CO₂" → "co2", substring match so compounds
  count; `whole_word` terms (ccs) only as whole words; no lemmatiser, no fuzzy matching (PR #28).
- Relevant = a `core` term, or any word starting with "klima" (minus `klima_prefix.exclude`, plus
  `klima_prefix.also`), or the bare word Klima/Klimas unless the sentence has a phrase from
  `klima_plain.exclude` (PR #28).
- klimatisch* counts only in the listed phrases, because it is often about weather (PR #28).
- Climate, not environment: biodiversity, Artenschutz, Umweltschutz stay out; ambiguous terms
  (`left_out`) are left out on purpose. Energy terms and sceptic markers are flags only; core + energy
  is a robustness variant (PR #28).
- Annotation policy for the relevance check (what counts as climate, edge cases):
  [annotation/README.md](../../annotation/README.md#relevance-check-is_climate) (PR #37).
- Quality check over all current rules, the same number per Bundestag term: 20 random flagged
  sentences (precision) and 10 unflagged ones (recall: 4 `left_out`, 3 energy, 3 main-topic);
  replaces the per-new-term design of PR #28 (PR #37).
- Labelled blind and independently by one team member and by Claude; disagreements decided by the
  policy (`is_climate_final`); precision and recall from `is_climate_final`, κ from the independent
  labels (PR #37).

## Gold set (#7)
Procedure: [annotation/README.md](../../annotation/README.md#agreement-and-adjudication-7).

- Disagreements are decided jointly by both annotators; the final labels are in
  `annotation/03_gold_final.csv` (`window_id, label, split`). The adjudication sheet stays local and is
  not in git (PR #41).
- Train / test split half and half, stratified by final label × party; cells with a single window are
  pooled; seed and share in `config/settings.yaml` (PR #41).

## Monthly panel (#8)
Details: [data.md, "Monthly panel"](data.md#monthly-panel).

- Long format, month × group: all, `dashboard_parties`, government / opposition; no minimum
  group size in the panel, sparse groups are handled in the analysis (PR #35).
- Attention (b) in the panel = `main_share` = main-topic speeches / speeches; `speech_share`
  (speeches with any climate sentence) is an extra column (PR #35).
- EM-DAT: the export of 3 Dec 2026 (EM-DAT version 2026-11-27) replaces the earlier one; both use
  the same file (SHA-256 in [data.md](data.md#disasters-em-dat)), no further re-export (PR #35).
- Panel columns: all EM-DAT `events_*` / `deaths_*` / `affected_*`, RKI `heat_deaths_de`,
  `temp_de`; flags `trends_break` (from 2016-11) and `spike` (2022-04, 2023-04) from
  `config/settings.yaml` (PR #35).
- The panel is the single monthly source for the dashboard (`energy` / `sceptic` included),
  written unrounded; stance columns follow once the shared prediction file exists (PR #35).

## Time series (#12, #14)
Details: [methods.md, "Time series"](methods.md#time-series-8-12-14).

- Detrending: natural cubic spline of time (6 df) plus calendar-month dummies, then z-scores;
  lags 0–3 per predictor, effect = sum of the lag coefficients; Newey-West, max. lag 6; Granger lags
  1–3; α = 0.05 (PR #42).
- Main model: Trends search term Klimawandel; disasters = number of events, as log(1 + x); deaths and
  affected are robustness variants (PR #42).
- H1 rule: Trends effect significant, larger than both physical effects, both Wald differences
  significant. H2 rule: German temperature effect positive and significant, larger than the global one,
  Wald difference significant; disasters DE vs. rest of world descriptive (PR #42).
- The Apr 2022 Trends spike stays in the main model; results are reported with the spike, with the
  spike month interpolated (mean of the neighbouring months) and without the spike months; H1 and
  H2 are both re-fitted in every robustness variant (PR #42).
- Effects are reported with 95 % confidence intervals, not p-values. Government vs. opposition and the
  heat-event study are descriptive only (PR #42).

## Paper (#15)
- Layout: DHBW Ravensburg template, English, type "Final Paper", APA 7 with biber (`maxcitenames=3`),
  serif font; lists of abbreviations, figures and tables only; chapters by CRISP-DM in the order and page
  budget of [paper.md](paper.md); statement of authorship and AI declaration in English ("we", two
  signatures); names of authors, lecturer and place only in the uncommitted `config/private.tex` (PR #39).
- The paper is written outside this repository and is neither linked nor named here (PR #40, #47, #53).

## Design (PR #54)
- One design system, "Streifen", for every visual: result figures, viz app, web page and the talk.
  Tokens in `config/design.yaml`, applied to figures by `src/plot_style.py`; one colour per data
  concept on every surface; IBM Plex Sans, also in the paper figures (PR #54).
- Project page and climate explorer: page chrome in the portfolio style of one author (Figtree, paper and
  olive) instead of Streifen and IBM Plex, data colours unchanged; the start page is an overview for
  readers who do not know the project, the hub moves to the local-only `hub.html`; no page scrolls
  sideways at 375 px (#58, PR #59).
- Warming stripes 2004–2026 from GISTEMP (`src/07c_warming_stripes.py`) as the README and app header,
  credited to Ed Hawkins (CC BY 4.0) (PR #54).
