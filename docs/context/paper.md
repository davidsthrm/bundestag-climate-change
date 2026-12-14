# Paper and presentation

Purpose: what has to be handed in, how it is graded, how the pages are split and when things are due.
Work items: #15 (paper), #16 (slides). `#N` = issue N of this repository.

## Format
- Paper: 8–10 pages, LaTeX, structured by CRISP-DM, in the separate private repo
  `bundestag-climate-change-paper` (submodule `paper/`, URL in `.gitmodules`), written in Overleaf
  with its GitHub sync. Layout: DHBW Ravensburg template (PR #39); build and private settings in the
  paper repo's README.
- Talk: 20 min, both present; slides in `slides/`.

## Required
- A research question.
- Join of a text source with a structured source.
- Comparison of methods on the same task.
- Validity via gold set (agreement reported) + error analysis.

## Grading
- Project 37 points: research question 7, data/join 7, methods 7, validity 7, report 9.
- Presentation 19 points.

## Page budget (~9 pages)
| Chapter | Pages |
|---|---|
| Introduction | 0.5 |
| CRISP-DM | 0.5 |
| Business understanding | 1 |
| Data understanding incl. join | 2 |
| Data preparation | 1 |
| Modeling | 1.5 |
| Evaluation | 1.5 |
| Deployment | 0.5 |
| Conclusion | 0.5 |

- The speech analyzer (protocol analyser and speech explorer in one tool, #23) is the deployment
  chapter, if we keep it (see [decisions.md](decisions.md), #33).
- The Astro app in `viz/` (online as part of the project page, #31) is only a helper for understanding
  the data, not the deployment.
- Key numbers per chapter: README of the matching `results/` phase.

## Limitations to report
Facts to cover in the evaluation or conclusion; numbers from the scripts named.
- Contra is mostly AfD: 27 of 32 gold contra windows, 13 of 16 in the test split
  (`results/3_data_preparation/tables/03_gold_split.csv`). A classifier can learn AfD speaking style
  instead of contra stance, and contra F1 rests on 16 test windows: report it with its bootstrap CI
  (PR #41 review).
- TF-IDF (#9) predicts contra almost only for AfD: 17.8 % of AfD windows, at most 2.2 % for each of the
  other five parliamentary groups (`data/processed/predictions/tfidf.csv`); in the test split both
  correct contra predictions are AfD windows. Its top contra features are forms of address ("Sie",
  "Ihre", "Ihrem"), not party names; removing party words from the text leaves F1 unchanged
  (`results/4_modeling/tables/03b_f1_test.csv`, `03b_tfidf_top_features.csv`).
- The sceptic markers of the lexicon occur in 1 of 32 gold contra windows, so the lexicon finds
  almost no contra (contra F1 0.118).
- Embeddings (#10) spread contra beyond AfD, but unevenly: 74.4 % of AfD windows, 9.6 % CDU/CSU,
  13.2 % GRÜNE, 5.5 % SPD (`data/processed/predictions/embeddings.csv`). In the test split 11 of 16
  contra predictions are correct (10 of them AfD), 3 are gold pro windows (GRÜNE, SPD). Removing party words
  lowers contra F1 from 0.688 to 0.647 (`03c_f1_test.csv`).
- The embedding model was chosen on general German classification benchmarks, none of them political.
- One speech has a window in the train and one in the test split (1 of 100 test windows).

## Dates (2026)
- 12 Dec: results frozen (internal).
- 14 Dec: paper final (internal).
- 15 Dec: dry run of the talk (internal).
- 16 Dec: submission.
- 17–18 Dec: talks; ours on 18 Dec, 9:00.
- The paper is written alongside: whoever builds a step writes its paragraphs; results and
  discussion after 12 Dec (#33).

## Still open with the lecturer
- Template: whether the DHBW layout is accepted.
- Citation style (the layout uses APA 7).
- AI documentation: whether the declaration and the table of AI use are required, and in which form.
- Talk language.
- Whether Q&A is inside the 20 min.
