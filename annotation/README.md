# Manual annotation
Both annotators label the same random sample (~200–300 stance windows) independently:
`pro` / `neutral` / `contra`. A window is a climate-relevant sentence ± 2 sentences of the same speech
(overlaps merged, at most 7 sentences, see `config/settings.yaml`).
- The label is the stance of the **whole window** toward climate action: a neutral hit sentence with
  clearly contra context is `contra`.
- If a window contains both positions (e.g. the speaker quotes the other side and rejects it),
  the **speaker's own position** decides. Compute inter-annotator agreement (Cohen's kappa),
resolve disagreements, then use the result as gold standard to evaluate step 3.

Label with `annotation/label.html`: open it in a browser, open your CSV, keys 1/0 (relevance) or
1/2/3 (stance), `S` saves the file. Labels stay in the browser until you save.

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
