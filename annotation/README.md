# Manual annotation
Both annotators label the same sample of 200 stance windows independently (`src/03_stance.py --gold`,
stratified by party and Bundestag term):
`pro` / `neutral` / `contra`. A window is a climate-relevant sentence ± 2 sentences of the same speech
(overlaps merged, at most 7 sentences, see `config/settings.yaml`).

## Stance guidelines (label)
Files: `annotation/03_gold_annotator_1.csv` and `_2.csv` (`id, text, label`), one per annotator; open
only your own. The key file `03_gold_sample.csv` (party, term, stratum) is not opened while labelling.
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
  the **speaker's own position** decides. Compute inter-annotator agreement (Cohen's kappa),
resolve disagreements, then use the result as gold standard to evaluate step 3.
