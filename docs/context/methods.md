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
  `src/02_relevance.py --sample`: 30 sentences per Bundestag term (210). For precision 20 random
  relevant sentences per term, so all current rules (core, klima prefix, standalone Klima) appear as
  often as in the data; for recall 10 unflagged sentences per term from groups where missed climate
  sentences are likely: 4 with a `left_out` term, 3 with the energy flag, 3 from main-topic speeches
  (a random draw from all ~5 M unflagged sentences would find almost none). Labelled by the rules in
  [annotation/README.md](../../annotation/README.md#relevance-check-is_climate), blind by one annotator
  (columns `kind`, `matched` and `lp` hidden), then κ against Claude labels; summary with `--summarise 2`.
- Result round 2: κ = 0.72 (88 % agreement) on the independent labels; the 25 disagreements were then
  decided by the policy (`is_climate_final`). Precision 98.6 % (95–100 % per term, no trend); misses are
  mainly sentences with a `left_out` term (17 of 28 about climate), none among 21 energy and 21
  main-topic sentences. Recall ≈ 97 % (worst case ≈ 84 %, one-sided 95 % upper bounds), estimated by
  `--summarise 2` from the group sizes (`02_relevance_check_2_recall.csv`); unflagged sentences outside
  the three groups are assumed to hold no climate sentences.
- Main-topic threshold (20 %, ≥ 2 hits) is kept for now; 3,111 speeches pass, 419 of them have
  ≤ 5 sentences.

## Stance (#6, #7, #9, #10, #11, #13)
- Labels: pro climate action / neutral / contra.
- Unit: window (hit sentence ± 2 sentences, same speech, overlaps merged, at most 7 sentences,
  longer ones split into nearly equal chunks); built by `src/03_stance.py`: 42,081 windows,
  schema in [data.md](data.md#stance-windows).
- Labelling rules: [annotation/README.md](../../annotation/README.md) (whole window; speaker's own
  position decides).
- Gold set: both annotators label the same sample (200 windows, `src/03_stance.py --gold`: 32 per party
  for the six parliamentary groups, equal per Bundestag term, plus 8 of fraktionslos / BSW; no oversampling
  of contra, a top-up only if fewer than ~25 contra after labelling, as a separate stratum with its own
  weight, drawn by a rule fixed before any method runs; stratum and weight in
  `annotation/03_gold_sample.csv`) independently (#6, #7);
  agreement reported as Cohen's κ overall and per class (class vs. rest); disagreements decided
  jointly (local sheet, not in git); final labels and split in `annotation/03_gold_final.csv`
  (`window_id, label, split`); half train / half test (100 / 100 of 200), stratified by label × party
  (contra is mostly AfD, so both halves keep each party's label mix), fixed seed (#7); procedure in
  [annotation/README.md](../../annotation/README.md#agreement-and-adjudication-7).
- Three methods on the same task: lexicon + TF-IDF baseline (#9), sentence embeddings +
  classifier (#10), LLM zero-/few-shot (#11).
- Method 1 (#9, `src/03b_stance_baseline.py`): lexicon = contra if the window has a `sceptic_markers`
  term, else pro if it has a `pro_markers` term, else neutral (`config/keywords_de.yaml`); TF-IDF (word
  1–2-grams + char 3–5-grams) + logistic regression with balanced class weights, fit on the 100 train
  windows only, settings fixed in advance (`stance_tfidf`), nothing tuned. Party is not an input; two
  shortcut checks: top coefficients per class flagged for party words (`03b_tfidf_top_features.csv`),
  and the same model refit with the party words removed from the text (`tfidf_masked` in `03b_f1_test.csv`).
- Method 2 (#10, `src/03c_stance_embeddings.py`): sentence embeddings + logistic regression (balanced
  class weights, C = 1, fit on the 100 train windows, nothing tuned; `stance_embeddings`). Main model
  Qwen3-Embedding-4B, fixed before any result: the highest mean score on the 8 German classification
  tasks of MTEB (public results repo) among models that run within our compute (Apple M4 Pro, 24 GB
  unified memory); Qwen3-Embedding-8B scores higher but needs 16 GB for its fp16 weights alone. None of the 8 tasks is political.
  Two further models are a sensitivity check, not a selection: Qwen3-Embedding-0.6B (model size) and
  multilingual-e5-large-instruct (another family). All three get the same task instruction and at most
  512 tokens, which cuts the end of 18 windows for Qwen3 and 4 for e5
  (of 42,081, instruction included). e5 (XLM-RoBERTa) cannot read more than 512 tokens; Qwen3 could read
  32k, but all three get the same limit so they see the same input. Qwen3's tokenizer makes more
  tokens from German text, so more of its windows are cut. Gold set: 1 window cut (train, neutral,
  548 tokens), no test window. Party check: the 200 gold windows are embedded again with the party
  words removed and the model refit (`<model>_masked` in `03c_f1_test.csv`).
- Evaluation: macro-F1 on the test split with bootstrap confidence intervals, compared with the
  lexicon baseline; error analysis for all three methods (#13). The gold sample is balanced by
  party, so macro-F1 is reported twice: unweighted on the sample, and weighted with the window
  weights (windows in the stratum / windows drawn, recomputed from the stratum counts because the
  CSV rounds to 2 decimals) as the estimate for all windows; the weighted one counts for the success
  criteria (PR #38).
- Evaluation script (#13, `src/03d_stance_evaluation.py`): every prediction file is scored on the 100
  test windows; a missing label counts as wrong. 95 % CIs by a percentile bootstrap over the test
  windows (`eval_bootstrap`, `eval_seed`); each test window comes from a different speech, so no
  cluster bootstrap is needed. The same draws serve every method, so the difference to the lexicon is
  a paired bootstrap ("above the lexicon" = point difference > 0; also reported: CI above 0). Error
  analysis: up to 50 errors per method, one category per error window
  ([annotation/README.md](../../annotation/README.md#error-analysis-13)).
- Interjections are not part of any window.
- H3 (`src/10_stance_groups.py`): label shares per party (the six parliamentary groups, all others as
  "other") and per government / opposition, for every method with a prediction file. Windows of one
  speech are not independent, so the speech is the unit: 95 % CI by a cluster bootstrap over speeches,
  tests by permutation of whole speeches (chi-square statistic, Cramér's V as effect size).
  Government vs. opposition also within the parties that were on both sides (CDU/CSU, FDP, GRÜNE,
  SPD), side permuted within party, because AfD and DIE LINKE were always in opposition. Settings `h3_*`.
- LLM (#11): zero-shot only; few-shot dropped because zero-shot already meets the criteria. Runs on the
  RTX 6000 server (16 parallel requests, ~0.3 s per window); the same model on the DGX Spark gave the same
  label for 95 % of 128 windows.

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
  opposition: the H1 model per side, descriptive only, no claim (exploratory).
- Disaster measure in the main model: number of events, as log(1 + x); deaths and affected are
  robustness variants ([decisions.md](decisions.md#time-series-12-14)).
- Robustness (#14): German anomaly instead of the global one; with and without the Trends spike
  months (Apr 2022, Apr 2023); break marker for the Klima topic from 2016-11.
  `src/09_robustness.py` re-fits the H1 and H2 models once per variant: spike month interpolated
  (mean of the neighbouring months, `trends_spikes`), without the spike months, second Trends export
  (also interpolated), Klima topic with break dummy, Klimaschutz topic (also interpolated), German
  temperature (H1 only), disaster deaths or affected instead of events, lags 1–3 only (`no_lag0`), H2
  with the German temperature alone (`temperature_de_alone`, plus their residual correlation); effects with confidence
  intervals and the rule verdict per variant in `results/5_evaluation/tables/09_robustness.csv`.
  H2 rule: German temperature effect positive and significant and larger than the global one, with a
  significant Wald difference (PR #42). Stance with the
  second-best method follows with H3.
- H1b, tone over time (exploratory, `src/08c_h1b_tone.py`): the H1 model with the pro share of the
  stance windows as outcome (pro / labelled windows per month). LLM labels are the main result, the
  embeddings labels a check (`h1b_methods`). Months with fewer than 10 labelled windows have no value
  (`h1b_min_windows`). Within parties quarterly, because party-months are sparse (median 15–41
  windows): counts summed, Trends and temperature averaged, disaster events summed before log(1 + x),
  calendar-quarter dummies, lags 0–1 quarters (0–5 months, about the horizon of the monthly lags
  0–3), Newey-West 3 (rule of thumb 0.75 · T^(1/3) for T ≈ 90 quarters) (`h1b_*`). Reported: effects with CIs and
  whether the H1 pattern holds; no "supported" claim. Descriptive: pooled pro share per group before /
  from Oct 2017 (`h1b_period_split`, AfD enters). The panel gets the stance counts from
  `src/06_merge.py` (`panel_stance_methods`).
