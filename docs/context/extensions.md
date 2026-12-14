# Extensions and future work

Purpose: ideas that are **not decided** and not part of the course project's scope.
An idea moves to [decisions.md](decisions.md) only after both team members agreed in an issue or PR.
Do not implement anything from this file without such an agreement.
Everything here is future work after the exam: GitHub issues with the label `future work`.

## Analysis
- Split `contra` into kinds (e.g. denial, delay, cost, "solutions won't work"), following an
  existing claim taxonomy.
- Speaker-level panel via `speaker_id`: separate "MPs changed their position" from "the
  composition of parliament changed".
- Correct the time-series estimates for stance-classifier error, using the gold set as a
  probability sample (design-based supervised learning, prediction-powered inference).
- Report how much the LLM stance results change across prompts and models.
- LLM neutral class: zero-shot labels 13 of 23 neutral test windows pro, mostly passing climate
  mentions (`mention_only`, #13); try few-shot examples or a fine-tuned classifier.
- Larger, more balanced test split: 13 of 16 contra test windows are AfD, so contra F1 partly
  measures "detects AfD" (#13).
- H1b within parties at monthly resolution once there are more labelled windows per party-month.

## Product (possible private extension after the course)
- Presentable, usable interface on top of the `viz/` app: clicking a month or party shows the
  speech windows behind the number, with a link to the protocol.
- Protocol analyser / speech analyzer (#23): agreed in [decisions.md](decisions.md), moved to after
  the exam.
- Viz app update with the pipeline outputs (#21).
- Portfolio README with pipeline visuals (branch `docs/portfolio-readme`), after paper and talk.
- Live monitor: scheduled update from Bundestag Open Data after each sitting week.
- Release of the gold set, the labelled windows and the best model; short workshop paper.
- Constraints for anything public: EM-DAT does not allow redistribution; stance labels per MP are
  model output about real people and need visible error rates and a link to the source speech.
