# Data

Purpose: per source, where it comes from, where it lies, what the columns are and what to watch out for.
Sources table, download commands and Trends export steps: [README.md, "Data sources"](../../README.md#data-sources).
URLs: `config/sources.yaml`. `data/` is not in git; each person builds it locally.
Columns below were read from the real files on 11 Nov 2026, unless marked otherwise.
`#N` = issue or pull request N of this repository.

## General
- Period: 2004-01 to 2026-09, monthly, 273 months (`start_date`, `end_date` in `config/settings.yaml`).
- `data/raw/MANIFEST.csv`: one row per downloaded file, 127 rows (incl. the EM-DAT export);
  columns `file`, `url`, `accessed_utc`, `bytes`, `sha256`. Written by `src/00_download.py`
  (manual exports: command in the README).
- Month key in all processed files: `month` as `YYYY-MM`.

## Speeches, 15th–20th Bundestag (PoliCorp-GermaParl2-PLUS)
- Origin: Zenodo, DOI 10.5281/zenodo.21295610, CC BY 4.0; `src/00_download.py policorp`.
- Raw: `data/raw/speeches/policorp/`: `policorp_lp-15.json` .. `policorp_lp-20.json`,
  `party_mapping.json` (list with `party`, `party_name`, `party_id`, `wiki`, `link`),
  `parliamentarians.json`, metadata PDF, zip.
- Period: corpus 1949 – 18 Mar 2025; used from 2004-01 (15th Bundestag covers 2004).
- Unit: one speech (contribution) per entry; `text_raw` = list of sentences with `type`
  speech / interjection / call to order.
- Caveats: ends with the 20th Bundestag (last session 18 Mar 2025); some wrong or empty parties,
  fixed via `config/party_overrides.yaml`.

## Speeches, 21st Bundestag (Bundestag Open Data XML)
- Origin: Bundestag Open Data, plenary protocol XML; `src/00_download.py wp21`.
- Raw: `data/raw/speeches/bundestag_wp21/` (103 XML files, `21001.xml` ..);
  `data/raw/speeches/bundestag_wp20_validation/` (session XML of the 20th Bundestag, to validate
  the converter); `data/raw/speeches/MdB-Stammdaten.zip` (MP master data, dated group memberships).
- Interim: `data/interim/wp21_policorp.json`, written by `src/01a_wp21_to_policorp.py`: object with
  `note` and `data` (list of 40,284 speeches).
- Fields per speech: `agenda_id`, `legislativeperiod`, `sessionno`, `date`, `source_file`,
  `agenda_type`, `agenda_nr`, `speech_id`, `speechno`, `speaker_id`, `name`, `role`, `position`,
  `party`, `party_id`, `topic`, `text_raw`, `source`.
- Period: since 25 Mar 2025.
- Caveats: `topic`, `agenda_type` and NER are not available (null); calls to order are not marked
  in the XML; government members have no party in the XML (filled in step 1); converter checked
  on 3 sessions of the 20th Bundestag (same contributions, identical text, sentence counts
  within 0.1 %); speeches are on average shorter than in earlier periods (PR #1).

## All speeches, sentence level
- File: `data/interim/sentences.parquet`, written by `src/01_speeches.py`.
- **From code, not verified on data:** one sentence per row; columns `speech_id`, `date`, `month`,
  `lp`, `sessionno`, `agenda_id`, `agenda_type`, `topic`, `role`, `position`, `speaker_id`, `name`,
  `party`, `party_source`, `party_in_government`, `seq_no`, `text`.
- Size according to #3: 5.14 M sentences in 206,915 speeches.
- Only sentences of type speech: interjections and calls to order are excluded.
- Only roles in `speaker_roles` (`config/settings.yaml`): mp, government, federal_council.
- Party = parliamentary group on the speech date; rules and exceptions (CDU/CSU merged, Linke
  group gap, overrides, ~50 speeches without party): [README.md, "Known caveats"](../../README.md#known-caveats).
- `party_in_government`: party is a coalition party on the speech date (`config/governments.yaml`);
  dates checked against the Bundestag Datenhandbuch, chapter 6, on 12 Nov 2026 (#4); the minority
  phase from 7 Nov 2024 is not a separate cabinet there but follows from the FDP dismissals (ch. 6.12).
- Months without sittings (e.g. August recess) have no sentences, so no attention value.

## Temperature
- Origin: DWD Climate Data Center (area mean Germany, monthly mean air temperature) and NASA
  GISTEMP v4 (global land-ocean index); `src/00_download.py temperature`.
- Raw: `data/raw/temperature/dwd/regional_averages_tm_01.txt` .. `_12.txt` (one file per calendar
  month); `data/raw/temperature/gistemp_GLB.Ts+dSST.csv` (one row per year, columns `Jan`..`Dec`,
  `J-D`, `D-N`, `DJF`, `MAM`, `JJA`, `SON`, missing value `***`).
- Processed: `data/processed/temperature_monthly.csv`, written by `src/04_temperature.py`:
  273 rows, 2004-01..2026-09; columns `month`, `temp_de`, `anomaly_de`, `anomaly_global`.
- Unit: °C; anomalies relative to 1991–2020 per calendar month.
- Caveat: GISTEMP raw anomalies are relative to 1951–1980; step 4 re-baselines them.

## Google Trends
- Origin: manual CSV export from Google Trends, region DE, each entry requested alone
  (steps in the README).
- Raw: `data/raw/trends/*.csv`: `A_term_klimawandel.csv`, `B_topic_klimaschutz.csv`,
  `B_topic_hitzewelle.csv`, `B_topic_klima.csv`; two columns `Time`, `<term>`, monthly,
  values 0..100. `data/raw/trends/check/A_term_klimawandel_2.csv`: second export of the main series
  on another day, same settings; not merged, only compared (#4).
- Processed: `data/processed/trends_monthly.csv`, written by `src/05_trends.py`: 1092 rows
  (4 terms × 273 months), 2004-01..2026-09; columns `month`, `term`, `index`, `file`.
- Terms: Klimawandel (main series, file `A_term_klimawandel.csv`), Klima, Klimaschutz, Hitzewelle
  (files `B_topic_*.csv`).
- Unit: index 0–100 within one export; values from different files are not on the same scale.
- Caveats (details in [README.md, "Known caveats"](../../README.md#known-caveats)):
  - Topic break 2016-11: `B_topic_klima` jumps ×3 when the climate-change topics drop to 0; use
    a break marker from 2016-11.
  - One-week spikes: Klimawandel Apr 2022 (= 100), Klimaschutz Apr 2023 (= 100); kept in the
    data, check results with and without these months.
  - Hitzewelle is dominated by summer 2026; values before 2018 are mostly 0–3.
  - Google samples the data and changed its collection on 1 Jan 2011, 2016, 2017 and 2022.
    Second export of the main series vs. the first: r = 0.998 (levels), r = 0.997 (month-to-month
    changes), max. difference 2 index points, 273 months (`results/2_data_understanding/tables/05_trends_reexport.csv`, #4).

## Disasters (EM-DAT)
- Origin: EM-DAT (CRED, UCLouvain), public.emdat.be, free for academic use after registration;
  licence does not allow redistribution. Manual export (login), steps in the README.
- Raw: `data/raw/disasters/public_emdat_custom_request.xlsx` (one file), sheets `EM-DAT Data`
  (10,994 rows, 47 columns) and `EM-DAT Info`; EM-DAT version 2026-11-27, exported 3 Dec 2026 (#8).
  Both team members use the same file: SHA-256 `2f639cfbd71b67069efdc3c5d50ac3f9f5e9f7c4ec879d66b17fa6ea349e496a`,
  5,004,487 bytes (PR #35). Export settings: classification Natural, all countries,
  start years 2000–2026. One row per event and country; `DisNo.` = `YYYY-NNNN-ISO`.
  Columns used: `DisNo.`, `Disaster Subgroup`, `ISO`, `Start Year`, `Start Month`, `Total Deaths`,
  `Total Affected`.
- Processed: `data/processed/disasters_monthly.csv`, written by `src/04b_disasters.py`: 273 rows,
  2004-01..2026-09; columns `month` and `events_*`, `deaths_*`, `affected_*` for `de` (Germany,
  ISO DEU), `row` (rest of world: events that did not hit Germany) and `global` (all countries);
  months without events = 0.
- Rules (#17): subgroups climatological, hydrological, meteorological (`config/sources.yaml`);
  events counted once per region by `DisNo.` without the country code; deaths and affected summed
  over rows; everything in the start month; blank deaths / affected = 0; events without start month
  dropped (45 rows with start year 2004–2026, 10 deaths).
- Caveats:
  - Germany: 56 events in 51 of 273 months; 48 of them also hit other countries (mostly European storms,
    floods, heatwaves). They are German events: in `de` with the German deaths / affected; their rows
    for the other countries (202,095 deaths, 2.3 M affected) count only in `global`, not in `row` (#17,
    PR #24). So deaths / affected of `de` + `row` are lower than `global`; events add up except in
    20 months where a German event starts in another month elsewhere.
  - Because the large European heatwaves 2022–2024 also hit Germany, `deaths_row` 2022–2024 is
    13–25 k per year, while `deaths_global` is 72–79 k.
  - 108 events start in different months in different countries and count in each of those months.
  - Heatwave deaths are not a usable German heat signal. EM-DAT enters European heatwaves a median
    of 13–16 months after they start (2022–2025), with deaths from later excess-mortality studies.
    The 2026 heatwave is in the export of 3 Dec 2026 (start 2026-05, 6,340 deaths; RKI: ~16,000). Before 2022, German heatwave deaths are
    almost missing (2018: none, 2019: 4; RKI estimates 9,000 and 7,400), and 2022–2024 they are
    2–3 times the RKI estimates (DE: 8,173 in 2022-05, 6,377 in 2023-07, 6,282 in 2024-06; 2,249 in
    2025-07). German heat deaths come from the RKI instead (#26).
  - Event counts: 227–334 events per year worldwide (2004–2025), about +8 % from 2004–2014
    (mean 260.5) to 2015–2025 (mean 281.7): a mild rise, no strong reporting trend.
  - Late reporting: 2026 has ~16 events per month worldwide vs. ~24–25 in 2023–2025, so the
    last months are incomplete.
  - Some events have a start month after the export date (2026-11, 2026-12); outside the window.
  - Per-year counts (unique events per year): `results/3_data_preparation/tables/04b_disasters_per_year.csv`.

## Climate-relevant sentences
- File: `data/interim/sentences_relevant.parquet`, written by `src/02_relevance.py` (#5).
- All 5,142,813 sentences with the columns of `sentences.parquet`, plus `relevant`,
  `hit_klima_prefix` (relevant only through the klima prefix rule), `hit_klima_plain` (only through
  the standalone word Klima), `energy`, `sceptic`, `matched` (matched core terms, or the klima words
  for prefix-only hits, `;`-separated), and per speech `speech_n`, `speech_hits`, `speech_share`,
  `main_topic`.
- 64,891 relevant sentences (1.26 %), 0.72 % in WP15 up to 2.11 % in WP21; 6,268 only through the
  prefix rule, 4,769 only through the standalone word Klima; 3,111 main-topic speeches.
- 7 months have no relevant sentence (small or constituent-session months): 2005-10, 2009-10,
  2012-07, 2013-10, 2015-08, 2017-10, 2021-10.
- Tables: `results/3_data_preparation/tables/02_counts_month_party.csv`, `02_keyword_hits.csv`,
  `02_klima_words.csv` (`word, n_sentences, rule`).

## Stance windows
- File: `data/interim/windows_stance.parquet`, written by `src/03_stance.py` (#32) from
  `sentences_relevant.parquet`.
- One row per window: hit sentence ± 2 speech sentences of the same speech (positions by `seq_no`;
  interjections are not in the data), merged only if they share a sentence, longer than 7 sentences
  split into ceil(n / 7) nearly equal chunks, larger first. Every hit sentence is in exactly one window.
- Columns: `window_id` (`<speech_id>_<seq_from>`), `speech_id`, `date`, `month`, `lp`, `party`,
  `party_in_government`, `role` (of the speech), `seq_from`, `seq_to` (`seq_no` of the first and last
  sentence), `n_sentences`, `n_hits`, `hit_seq` (`seq_no` of the hit sentences, `;`-separated), `text`
  (sentences joined with a space), `matched` (terms of the hit sentences, `;`-separated), `energy`,
  `sceptic` (flag in any sentence of the window), `main_topic` (of the speech).
- `seq_no` keeps the numbering with interjections, so `seq_to - seq_from + 1` can be larger than
  `n_sentences`.
- 42,081 windows in 19,710 speeches, 215,990 sentences; 127 one-sentence windows (one-sentence speeches).
- Table: `results/3_data_preparation/tables/03_windows_party_lp.csv`
  (`party, lp, n_windows, n_hits, mean_sentences, n_sceptic`).

## Stance predictions
- One file per method: `data/processed/predictions/<method>.csv` with columns `window_id, method, label`,
  one row per window. `method`: lexicon, tfidf, embeddings, llm; `label`: pro, neutral, contra.
- Read by the evaluation and the speech analyzer; gold labels join on `window_id`.
- `lexicon` and `tfidf` are written by `src/03b_stance_baseline.py` (#9); the tfidf labels of the 100
  gold train windows are in-sample.
- `embeddings` is written by `src/03c_stance_embeddings.py` (#10) with the main model Qwen3-Embedding-4B;
  its labels of the 100 gold train windows are in-sample. The embeddings themselves are cached in
  `data/interim/embeddings/<model>.npy` (row order of `windows_stance.parquet`), `<model>_masked.npy`
  (the 200 gold windows without party words) and `<model>.json` (runtime).
- `llm.csv` (`src/03c_stance_llm.py`, #11) has one extra column, `prompt_version` (hash of model and prompt);
  an empty `label` means the answer had no valid label, also after one retry with twice the token budget.
  Runs are logged in
  `results/4_modeling/tables/03c_llm_runs.csv`.

## Heat-related deaths (RKI)
- Origin: RKI weekly report on heat-related mortality ("Wochenbericht zur hitzebedingten Mortalität"),
  `src/00_download.py rki`; URLs in `config/sources.yaml` (`rki_heat`). RKI terms (rki.de/legal-notice):
  quoting and scientific use with source citation allowed, no editing of the content (#26).
- Raw: `data/raw/heat/rki_hitzemortalitaet_weekly.csv` (`Berichtsdatum`, `Jahr`, `Woche`, `Halbjahr`,
  `Wochenmitteltemperatur`, `Wochen_Einordnung` normal / heiß, `Tot_gesamt`, `Modell` mit / ohne Hitze,
  `Modell_Punktschätzer`, `Modell_untere_PG`, `Modell_obere_PG`; `;`-separated, decimal comma, `NA`);
  model values only for summer weeks 15–40, 2016–2026 (2026 up to week 37, report of 24.09.2026).
  `data/raw/heat/rki_hitzemortalitaet_yearly.csv` (`Berichtsdatum`, `Jahr`, `Modell_Punktschätzer`,
  `Modell_untere_PG`, `Modell_obere_PG`, `Bevölkerung`; thousands with `.`), 2016–2026.
- Before 2016: `config/heat_deaths_paper.yaml`, eTable of Winklmayr et al. 2022 (2004–2021, estimate
  and 95 % CI), copied by hand because the PMC page blocks scripted downloads. The article is
  "all rights reserved"; we quote 18 numbers with citation. The UBA indicator GE-I-2 shows the same
  RKI series 1992–2021 only as a chart and PDF factsheet, no data file, so it is not used.
- Processed (`src/04c_heat_mortality.py`):
  - `data/processed/heat_mortality_monthly.csv`: 129 rows, 2016-01..2026-09; `month`,
    `heat_deaths_de` (sum of weekly "mit" − "ohne Hitze"; week → month of its Thursday),
    `weeks_modelled` (0 in winter, where `heat_deaths_de` = 0; 0 vs. missing is open in #26).
  - `data/processed/heat_mortality_yearly.csv`: 23 rows, 2004–2026; `year`, `heat_deaths_de`, `lower`,
    `upper`, `source` (paper before 2016, RKI report from 2016).
- Caveats:
  - Model estimates, revised during the summer; the report date is in `source`.
  - Weekly sums are close to the RKI yearly values but not identical (max. 127 deaths apart in 2018,
    max. 6.1 % in 2016), so the RKI probably aggregates the year separately;
    `results/3_data_preparation/tables/04c_heat_yearly_check.csv`.
  - Paper (older model) vs. report, 2016–2021: 1,800 / 1,400, 1,400 / 1,280, 8,700 / 9,000,
    6,900 / 7,400, 3,700 / 3,500, 1,700 / 1,640.
  - Heat kills with a delay: June 2026 heat week 26 = 5,716, week 27 = 3,908; together the ~9,600 the
    RKI report attributes to the heat week 26. Week 27 counts in July, so monthly values split
    heatwaves at month ends.
  - Small negative values in cool weeks (min. −43 per week), e.g. 2026-04 = −21; kept, as in the
    RKI yearly sums.
  - 2026-09 has only 2 modelled weeks (report ended with week 37).

## Dashboard tables
- Written by `src/07_dashboard_tables.py` (#31): `07_monthly.csv` from `panel_monthly.csv` (group `all`, #8),
  the other tables from `sentences_relevant.parquet`; into `results/2_data_understanding/tables/`; committed, read by `viz/` and the
  project page. Aggregates only: no sentence text, no speaker names, no EM-DAT.
- Climate / energy / sceptic = the step-2 flags `relevant`, `energy`, `sceptic`. Window and lags:
  `dashboard_*` in `config/settings.yaml`.
- `07_monthly.csv`: 273 months; `month, sentences, climate, energy, sceptic, speeches, climate_speeches,
  main_topic, share, speech_share, share_12m, temp_de, anomaly_de, anomaly_global, anomaly_de_12m,
  anomaly_global_12m`, one column per Trends term and its `_12m` mean. Months without sittings have
  empty counts.
- `07_correlations.csv` (`target, driver, lag0, lag1, lag3, lag12, lag0_12m`), `07_party_year.csv`,
  `07_party_total.csv`, `07_gov_year.csv`, `07_lp.csv`, `07_role.csv`, `07_keywords_year.csv`
  (`term, group, year, n`, every term × year, zeros included).

## Monthly panel
- File: `data/processed/panel_monthly.csv`, written by `src/06_merge.py` (#8). Long format: one row
  per month × group, 273 months × 10 groups = 2,730 rows.
- `group_type` / `group`: `all` / `all`; `party` / one of `dashboard_parties`; `side` / `Government parties`
  or `Opposition` (`party_in_government` on the speech date). Speeches without party or government status
  count only in `all` (up to 0.55 % of a month's sentences).
- Attention: `sentences`, `climate` (relevant sentences), `share` = climate / sentences (measure a);
  `energy`, `sceptic` (sentences with the step-2 flags);
  `speeches`, `main_topic` (main-topic speeches), `main_share` = main_topic / speeches (measure b);
  `climate_speeches` (≥ 1 relevant sentence), `speech_share` = climate_speeches / speeches.
- Exogenous, the same on every row of a month: `temp_de`, `anomaly_de`, `anomaly_global`; the Trends
  terms `Klimawandel`, `Klima`, `Klimaschutz`, `Hitzewelle`; `events_*`, `deaths_*`, `affected_*` for `de`,
  `row`, `global` (EM-DAT); `heat_deaths_de` (RKI, from 2016-01, empty before).
- Flags: `trends_break` = 1 from `trends_break_month` (2016-11), `spike` = 1 in `spike_months`
  (2022-04, 2023-04); both in `config/settings.yaml`.
- Months without sittings (28 in `all`) and party-months without a speech have empty counts and shares,
  not 0. Sparse groups: AfD 98 months, BSW 15, FDP 189, the others 245.
- Stance per method in `panel_stance_methods` (llm, embeddings; only if its prediction file exists):
  `<method>_windows` (windows with a valid label), `<method>_pro`, `_neutral`, `_contra`, and
  `<method>_pro_share` = pro / windows; windows count in the month and group of their speech, empty
  where a month or group has no window (H1b).
- Values are written unrounded. `07_monthly.csv` is built from group `all`.
