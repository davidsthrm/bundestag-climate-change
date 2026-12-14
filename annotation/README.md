# Manual annotation
Both annotators label the same sample of 200 stance windows independently (`src/03_stance.py --gold`,
stratified by party and Bundestag term):
`pro` / `neutral` / `contra`. A window is a climate-relevant sentence ± 2 sentences of the same speech
(overlaps merged, at most 7 sentences, see `config/settings.yaml`).

## Stance guidelines (label)
Files: `annotation/03_gold_annotator_1.csv` and `_2.csv` (`id, text, label`; label.html can add an
`unsure` column, which `--kappa` and `--final` ignore), one per annotator; open only your own. The key
file `03_gold_sample.csv` (party, term, stratum) is not opened while labelling.
In `label.html`: 1 = pro, 2 = neutral, 3 = contra.

Question: what is the **speaker's own stance toward climate action** in the whole window? Climate
action = limiting climate change (mitigation) or adapting to it. Label the position only; do not
judge whether it is true, legal or morally right.

pro
- Supports climate protection or more, faster or more ambitious action; treats climate change as a
  serious problem that needs action.
- Criticises others (government, parties, other countries) for doing too little.
- Prefers another instrument but affirms the goal.
- Examples: "Wenn wir die Pariser Klimaschutzziele einhalten wollen, dann müssen wir mehr Tempo
  machen, dann müssen wir schnell mehr für den Klimaschutz tun." · "… dass diese Bundesregierung zu
  wenig beim Klimaschutz tut, dass mehr Ambition notwendig ist." · "Die FDP will mehr Klimaschutz zu
  geringeren Kosten für Unternehmen und Verbraucher." (instrument / cost, goal affirmed)

contra
- Rejects, ridicules or wants less climate action; denies or downplays climate change or its human
  cause; calls climate policy ideological, hysterical or harmful and rejects it.
- Delay arguments used against (more) action: others first (e.g. China), Germany's share is too
  small, too expensive, technology will solve it later, too late anyway.
- Other topics matter more, so less or no climate action.
- Supports only adaptation and rejects or downplays mitigation or the human cause.
- Examples: "Statt Klimapanik und unsinniger Energiewende wäre eine familienpolitische Wende in
  Deutschland notwendig." · "Man kann nicht auf deutschem Boden das Weltklima retten, indem man den
  Deutschen das Heizen verteuert, die Industrie abwürgt, den Verbrennungsmotor verbietet"

neutral
- Factual, descriptive or procedural, with no evaluative position of the speaker (figures, agenda,
  describing a motion).
- Rejects a single measure without rejecting climate action as such and without naming a better way.
- Cost or social concerns without rejecting climate action; energy topics without a recognisable
  climate position; adaptation described only factually.
- Examples: "Jetzt komme ich zum Kernthema Ihres Antrags, dem Klimaschutz." · "Ein Tempolimit wird
  weder das Weltklima retten noch die Verkehrssicherheit signifikant verbessern." (one measure, no
  rejection of climate action)

Edge cases
- Quotes: the speaker's own position decides. "Herr Seehofer sagte, der Klimaschutz müsse jetzt
  hintangestellt werden, da im Augenblick wichtigere Dinge zu erledigen seien." is contra only if
  the speaker agrees with the quote; usually it is quoted to criticise it (then pro).
- Irony: label the intended meaning. "Die absurde Idee, wir könnten mit planwirtschaftlichen
  Maßnahmen das Klima retten, ist genauso vermessen wie realitätsfern." = contra; "So werden wir
  weder unsere Wirtschaft modernisieren und ökologisieren noch das Weltklima retten." = pro (too
  little action).
- Same fact, different use: "Der jährliche Anstieg der CO2-Emissionen Chinas ist so hoch wie die
  gesamten CO2-Emissionen Deutschlands in einem Jahr." is neutral on its own, contra if used against
  German action, pro if used to call for more international effort.
- Adaptation: supports adaptation and rejects or downplays mitigation or the human cause = contra;
  supports adaptation without rejecting mitigation = pro; describes it only = neutral.
- No recognisable own position in the window = neutral.
- "Too small to matter": against one measure = neutral ("Ein Tempolimit wird weder das Weltklima
  retten …"); against German or EU climate action as such, or with "so we should do less" = contra
  ("Mit einem Anteil von gerade einmal 2 Prozent … kaum einen Einfluss auf das Klima") (PR #38).
- The label is the stance of the **whole window** toward climate action: a neutral hit sentence with
  clearly contra context is `contra`.
- If a window contains both positions (e.g. the speaker quotes the other side and rejects it),
  the **speaker's own position** decides.

Label with `annotation/label.html`: open it in a browser, open your CSV, keys 1/0 (relevance) or
1/2/3 (stance), `S` saves the file. Labels stay in the browser until you save.

## Agreement and adjudication (#7)
1. `python src/03_stance.py --kappa`: Cohen's κ overall and per class (class vs. rest) and the
   confusion table in `results/3_data_preparation/tables/`; the windows where the labels differ go to
   `annotation/03_gold_disagreements.xlsx`, a local working sheet that is not in git. A sheet that
   already has a `label_final` is not overwritten.
2. Both annotators decide each disagreement together with these guidelines: `label_final`
   (pro / neutral / contra) and a short reason in `reason_final`.
3. `python src/03_stance.py --final`: the final label is the shared label where both agree, otherwise
   `label_final`; written to `annotation/03_gold_final.csv` (`window_id, label, split`), the gold file
   in git. It stops if fewer than `gold_contra_min` contra windows remain (top-up rule in
   [methods.md](../docs/context/methods.md#stance-6-7-9-10-11-13)). Then half train / half test
   (100 / 100 of 200 windows), stratified by label × party, so each party keeps its label mix in both
   halves; cells with a single window are pooled, and a pool of one joins the largest cell
   (`gold_test_share`, `gold_split_seed` in `config/settings.yaml`). Counts per label, party and
   label × party in `results/3_data_preparation/tables/03_gold_split.csv`.

## Error analysis (#13)
`python src/03d_stance_evaluation.py` writes `annotation/03d_errors.csv`: every test-split error per
method (at most `eval_max_errors`, seeded sample), with gold and predicted label. One category per
error = the main difficulty of the window, independent of the method; `category_draft` is a first
pass by Claude, `category` the final one after an author's check, `note` a short reason.
`--summarise` counts the final categories per method. Current sheet: all 83 error windows drafted by
Claude; one author spot-checked one example per category (9) and kept every draft, so `category` =
`category_draft`. In the paper: "drafted with an LLM assistant, spot-checked by an author".

| Category | The window … |
|---|---|
| implicit | shows its stance only through demands, targets, figures or praise of an instrument, without evaluative climate wording |
| criticism_direction | criticises others (government, parties); the direction is misread, e.g. "too little climate action" read as contra, an attack on climate policy read as pro |
| mention_only | names climate only in passing or descriptively (gold neutral, read as pro) |
| irony_polemic | carries its stance through irony, sarcasm, scare quotes or insults |
| quoted_opponent | reports another speaker's position the speaker does not share |
| negation | turns on a negated climate statement ("ist kein Beitrag zum Klimaschutz") |
| mixed | holds a "yes, but": affirms one part (environment, the goal) and rejects another |
| procedural | is mainly agenda, budget lines or procedure |
| energy_only | argues energy policy (prices, supply, technology) from which the climate stance follows |
| other | none of the above |

## Relevance check (is_climate)
Question: is this sentence about climate change or climate policy? Judge the sentence alone;
do not guess the rest of the speech. A mention is enough: a sentence on another topic that uses
climate as an argument or attribute counts (klimaverträglich, decarbonisation as one item of a list).

1 = climate
- Climate change and its effects: warming, sea-level rise, glaciers, extreme weather, drought and
  heat as signs of a changing climate; also doubting or denying them.
- Climate targets and agreements: 1.5 / 2 degrees, Paris, Kyoto, climate neutrality, treibhausneutral.
- Climate policy: emissions trading / ETS, CO2 price, CCS / CCU, decarbonisation, adaptation,
  climate finance, greenhouse-gas emissions (CO2, methane, F-gases) and their reduction.
- Climate protest as such: Fridays for Future or Letzte Generation protests, strikes, blockades,
  demands; derogatory climate words (Klimahysterie, Klimareligion, Klimaspinner).

0 = not climate
- Energy only: renewables, Energiewende, coal or nuclear exit, energy security, fossil dependence,
  unless the sentence names climate, greenhouse gases or decarbonisation.
- Air pollution and local emissions: NOx, particulate matter, diesel limit values, emissions near homes.
- Weather or "Klima" as local conditions (klimatisch bedingt viel Regen), without climate change.
- Environment without climate: biodiversity, overfishing, waste.
- Climate groups as actors in another topic: extremism, criminal proceedings, police, party
  politics, foreign policy.
- Sentences that name a climate topic only to say it is not the topic.

Edge cases
- "Emissionen" without qualifier: 1 if the sentence points to greenhouse gases (industry,
  agriculture, emission allowances, low-emission fuels or cars), 0 if it points to pollution or health.
- Fragments: label only what is visible; no visible climate content = 0 ("menschengemacht." -> 0).
- Unsure: 1 only if a reader who sees just this sentence would say it is about climate.
