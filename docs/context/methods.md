# Methods

Purpose: the conventions for relevance, stance and time-series analysis, with the issue where each is worked on.
Agreed thresholds and criteria: [decisions.md](decisions.md). Values: `config/settings.yaml`.
`#N` = issue or pull request N of this repository.

## Relevance (#5)
- Keyword dictionary `config/keywords_de.yaml`; script `src/02_relevance.py`.
- Matching: text lowercased, "co 2" / "co₂" normalised to "co2" (2,034 sentences write CO 2 with a
  space), then substring match, so compounds match (klimaschutz -> Klimaschutzgesetz); `ccs` only as
  a whole word. No lemmatiser, no fuzzy matching: no typos were found.
- Relevant = any `core` term, or any word starting with "klima" (`klima_prefix`, PR #28 review:
  except klimaanlage, klimatisier, klimastiftung, klimatisch, klimax, klimakter; plus weltklima,
  waldklimafonds; parts of hyphenated words count as words, eu-klimafonds -> klimafonds), or the
  standalone word Klima/Klimas/"Klima-..." unless the sentence has a phrase from
  `klima_plain.exclude` (metaphors such as "politisches Klima").
- klimatisch* is half weather, so only the phrases klimatische(n) veränderung, klimatisch bedingt,
  klimatischen auswirkung are core.
- co2-preis and co2-steuer are listed under `energy` but are always core too, through "co2".
- Boundary: climate, not environment. Biodiversity, Artenschutz, Umweltschutz stay out; ambiguous
  terms are left out on purpose (`left_out` in `config/keywords_de.yaml`: emission, methan,
  menschengemacht, ausstoß, emittier, bepreisung, transformationsfonds; PR #28 review).
- `energy` and `sceptic_markers` are flags only (15,511 of 18,481 energy sentences have no climate
  term). Core + energy is a robustness variant.
- Word list for the slides: every word containing "klima" with its sentence count and rule,
  `results/3_data_preparation/tables/02_klima_words.csv`.
- Output unit: sentence (attention a) and speech (main topic b), see decisions.md.
- Quality, round 1 (rules before the PR #28 review): `annotation/02_relevance_check.csv` (80 core
  hits spread over the terms, 20 standalone-Klima hits, 50 unflagged sentences containing "klima"),
  summary `results/3_data_preparation/tables/02_relevance_check_summary.csv`; labels by Claude.
  44 of 50 unflagged "klima" sentences were about climate, which led to the prefix rule.
- Quality, round 2 (current rules): `annotation/02_relevance_check_2.csv`, written by
  `src/02_relevance.py --sample`: up to 10 sentences flagged only through each new core term, 20
  only through the prefix rule, and for recall 50 unflagged sentences from groups where missed climate
  sentences are likely: 20 with a `left_out` term, 15 with the energy flag, 15 from main-topic speeches
  (a random draw from all ~5 M unflagged sentences would find almost none). Labelled blind by one
  annotator (columns `kind` and `matched` hidden), then κ against Claude labels; summary with
  `--summarise 2`.
- Main-topic threshold (20 %, ≥ 2 hits) is kept for now; 3,111 speeches pass, 419 of them have
  ≤ 5 sentences.

## Stance (#6, #7, #9, #10, #11, #13)
- Labels: pro climate action / neutral / contra.
- Unit: window (hit sentence ± 2 sentences, same speech, overlaps merged, at most 7 sentences,
  longer ones split into nearly equal chunks); built by `src/03_stance.py`: 42,081 windows,
  schema in [data.md](data.md#stance-windows).
- Labelling rules: [annotation/README.md](../../annotation/README.md) (whole window; speaker's own
  position decides).
- Gold set: both annotators label the same sample (~200–300 windows) independently (#6, #7);
  agreement reported as Cohen's κ; disagreements resolved; train/test split (#7).
- Three methods on the same task: lexicon + TF-IDF baseline (#9), sentence embeddings +
  classifier (#10), LLM zero-/few-shot (#11).
- Evaluation: macro-F1 on the test split with bootstrap confidence intervals, compared with the
  lexicon baseline; error analysis for all three methods (#13).
- Interjections are not part of any window.

## Time series (#8, #12, #14)
- Monthly panel from `src/06_merge.py` (#8, PR #35): attention (a) and (b) per month × group,
  temperature, Trends, disasters (#17), RKI heat deaths; stance shares follow. Columns and
  groups: [data.md, "Monthly panel"](data.md#monthly-panel).
- Detrend and deseasonalize all series before testing (shared upward trend 2004–2026 would
  otherwise produce a spurious correlation).
- Regression attention ~ Trends + temperature + disasters, with lags, standardized coefficients,
  Newey-West standard errors (#12).
- Wald test for the difference between the Trends coefficient and the physical-signal coefficients.
- Granger test = temporal order (which series moves first), not causation: both can react to the
  same events.
- Months without sittings are missing, not 0; for Granger the first month after each recess is
  dropped too.
- H2: same model with German vs. global predictors.
- H2, heat deaths (proposed in PR #27): RKI heat-related deaths 2016–2026, descriptive weekly event study
  (heat weeks vs. attention), not a predictor; winter weeks = 0 (#26). `src/08b_heat_events.py`: RKI heat
  weeks ("heiß") grouped into episodes; attention in the last 2 sitting weeks before vs. the first 2 after
  each episode, and the weeks until parliament sits again (#12).
- Implementation: `src/08_timeseries.py` (#12): spline trend + calendar-month dummies removed, z-scores,
  lags 0–3, effect = sum of the lag coefficients, H1 / H2 / Granger; settings `ts_*`. Government vs.
  opposition: the H1 model per side, compared descriptively (exploratory).
- Open: which disaster measure enters the main model (count, deaths or affected) (#17, #12).
- Robustness (#14): German anomaly instead of the global one; with and without the Trends spike
  months (Apr 2022, Apr 2023); break marker for the Klima topic from 2016-11.
  `src/09_robustness.py` re-fits the H1 model once per variant: without the spike months, second
  Trends export, Klima topic with break dummy, Klimaschutz topic, German temperature, disaster deaths
  or affected instead of events; table `results/5_evaluation/tables/09_robustness.csv`. Stance with the
  second-best method follows with H3.
