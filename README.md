<img alt="Warming stripes: global temperature anomaly per year, 2004 to 2026, from blue (cooler) to red (warmer)." src="results/2_data_understanding/figures/07c_warming_stripes.svg" width="100%">

<sub>Warming stripes after Ed Hawkins (CC BY 4.0), computed from NASA GISTEMP.</sub>

# Heat without debate? Climate change in the German Bundestag, 2004–2026

**Does the Bundestag follow the climate or the headlines?**

We took every sentence of every Bundestag speech from January 2004 to September 2026 (5.14 million),
found the ones about climate and labelled the stance of each passage as pro climate action, neutral or
contra. Month by month, we compared this with temperature and climate disasters and with Google searches.

| Question | Result |
|---|---|
| Does climate talk follow searches more than temperature and disasters? (H1) | no: the effect of searches is positive but not significant and does not survive the robustness checks |
| Does it react more to German than to global signals? (H2) | no: partly in the main model, but not once the April 2022 search spike is handled |
| Does the share of pro stance follow them? (H1b, exploratory) | no significant effect, overall or within a party |
| Do parties differ in stance? (H3) | yes, strongly (Cramér's V 0.50) |
| How well do the stance methods work? | macro-F1 on 100 gold windows: LLM 0.757, embeddings 0.722, TF-IDF 0.393, lexicon 0.255 |

![Share of pro windows over time: all parties monthly from 2004, the six parliamentary groups quarterly.](results/4_modeling/figures/08c_pro_share.png)

**Answer:** neither, in a way that holds up. What changed the tone was who sits in parliament: the pro
share fell from 0.85 to 0.75 when the AfD came in in 2017, while within each of the other parties it
moved by about 0.03 at most.

Hypotheses, how to reproduce every result, data sources and caveats: [docs/dev.md](docs/dev.md).
Numbers with confidence intervals: the README in each folder of [results/](results/).
Interactive climate explorer: https://davidsthrm.github.io/bundestag-climate-change/

<sub>Student project for a university NLP module, team of two; the paper and the talk are handed in
separately. Python, pandas, statsmodels, scikit-learn, sentence-transformers, gpt-oss-120b. Raw data is
not included; sources and terms in [docs/dev.md](docs/dev.md#data-sources), AI use in
[docs/dev.md](docs/dev.md#use-of-ai-tools).</sub>
