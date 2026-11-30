# Paper and presentation

Purpose: what has to be handed in, how it is graded, how the pages are split; due dates are GitHub milestones.
Work items: #15 (paper), #16 (slides). `#N` = issue N of this repository.

## Format
- Paper: 8–10 pages, LaTeX in `paper/`, structured by CRISP-DM.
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

- The protocol analyser is the deployment chapter, if we keep it (see [decisions.md](decisions.md)).
- The Astro app in `viz/` is only a helper for understanding the data, not the deployment.
- Key numbers per chapter: README of the matching `results/` phase.

## Dates
Only in the GitHub milestones: [Paper submitted](https://github.com/davidsthrm/bundestag-climate-change/milestone/1)
and [Talk ready](https://github.com/davidsthrm/bundestag-climate-change/milestone/2).

## Still open with the lecturer
- Template.
- Citation style.
- Talk language.
- Whether Q&A is inside the 20 min.
