---
marp: true
paginate: true
title: Heat Without Debate?
lang: de
style: |
  section {
    font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
    background: #ffffff; color: #191919;
    padding: 56px 72px 48px; font-size: 26px; line-height: 1.4;
    justify-content: flex-start;
  }
  h1 { font-size: 44px; font-weight: 700; color: #191919; margin: 0 0 6px; letter-spacing: -0.5px; }
  h2 { font-size: 26px; font-weight: 400; color: #666666; margin: 0 0 28px; }
  h3 { font-size: 22px; color: #257de0; text-transform: uppercase; letter-spacing: 1.5px; margin: 0 0 8px; }
  strong { color: #191919; }
  ul { margin: 0; padding-left: 1.1em; } li { margin: 6px 0; }
  li::marker { color: #257de0; }
  section::after { color: #9c9c9c; font-size: 16px; }
  header { color: #9c9c9c; font-size: 16px; }
  img { display: block; margin: 0 auto; }
  .muted { color: #666666; } .small { font-size: 19px; }
  .cols { display: grid; grid-template-columns: 1fr 1fr; gap: 40px; align-items: start; }
  .cols3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; }
  .cols4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; }
  .tile { background: #f5f7fa; border-radius: 14px; padding: 18px 22px; }
  .tile b { display: block; font-size: 40px; line-height: 1.1; color: #191919; }
  .tile span { color: #666666; font-size: 18px; }
  .tile.accent { background: #257de0; } .tile.accent b, .tile.accent span { color: #ffffff; }
  .badge { display: inline-block; font-size: 15px; padding: 2px 10px; border-radius: 99px;
           background: #fff3d6; color: #7a5200; vertical-align: middle; margin-left: 8px; }
  .hyp { display: grid; grid-template-columns: 70px 1fr; gap: 6px 14px; margin: 10px 0; }
  .hyp div:nth-child(odd) { font-weight: 700; color: #257de0; }
  .flow { display: flex; gap: 10px; align-items: stretch; margin-top: 10px; }
  .flow div { flex: 1; background: #f5f7fa; border-radius: 12px; padding: 14px; font-size: 19px; }
  .flow div b { display: block; font-size: 21px; margin-bottom: 4px; }
  .arrow { flex: 0 0 auto !important; background: none !important; padding: 14px 0 !important; color: #9c9c9c; font-size: 28px !important; }
  /* method chart: categorical slots 1-4, values on the bars */
  .chart { display: grid; grid-template-columns: repeat(4, 1fr); gap: 28px; height: 330px; position: relative; margin-top: 14px; }
  .grp { display: flex; flex-direction: column; justify-content: flex-end; }
  .bars { display: flex; gap: 6px; align-items: flex-end; height: 290px; border-bottom: 2px solid #c7c7c7; }
  .bar { flex: 1; border-radius: 4px 4px 0 0; position: relative; }
  .bar i { position: absolute; top: -24px; left: 0; right: 0; text-align: center; font-style: normal; font-size: 15px; color: #191919; }
  .grp p { text-align: center; margin: 8px 0 0; font-size: 19px; color: #666666; }
  .crit { position: absolute; left: 0; right: 0; bottom: calc(40px + 290px * 0.6); border-top: 2px dashed #191919; }
  .crit span { position: absolute; right: 0; top: -26px; font-size: 15px; background: #fff; padding: 0 4px; }
  .legend { display: flex; gap: 22px; font-size: 18px; color: #666666; margin-top: 4px; }
  .legend i { display: inline-block; width: 14px; height: 14px; border-radius: 3px; margin-right: 6px; vertical-align: -1px; }
  .s1 { background: #257de0; } .s2 { background: #f47230; } .s3 { background: #00b894; } .s4 { background: #f2a600; }
  section.title { background: #191919; color: #efefef; justify-content: center; }
  section.title h1 { color: #ffffff; font-size: 64px; } section.title h2 { color: #9c9c9c; }
  section.title::after { display: none; }
  section.divider { background: #257de0; color: #ffffff; justify-content: center; }
  section.divider h1 { color: #ffffff; } section.divider h2 { color: #d9e8fb; }
---

<!-- _class: title -->

# Heat Without Debate?
## Parlamentarische Aufmerksamkeit für den Klimawandel im Deutschen Bundestag, 2004–2026

<p class="muted small">NLP-Projekt · 18. Dezember 2026</p>

<!-- Teil 1 (Minute 0–10). Einstieg mit der Hitze-Zahl auf der nächsten Folie. -->

---

### Motivation

# Das Klima ändert sich langsam. Die Debatte springt.

<div class="cols3" style="margin-top:28px">
<div class="tile accent"><b>16.000</b><span>geschätzte Hitzetote in Deutschland im Sommer 2026 (RKI)</span></div>
<div class="tile"><b>0,49 %</b><span>aller Sätze im Plenum waren 2006 Klima-Sätze</span></div>
<div class="tile"><b>2,29 %</b><span>waren es 2025, mit Spitzen 2007 und 2019</span></div>
</div>

<p style="margin-top:36px">Reagiert der Bundestag auf das <b>Klima selbst</b> – oder darauf, wie sehr sich die <b>Öffentlichkeit</b> gerade dafür interessiert?</p>

<!-- Zwei Erklärungen: physisches Signal vs. öffentliche Aufmerksamkeit. Neu: Monat für Monat über 22 Jahre, plus Stance der Parteien. -->

---

### Business Understanding

# Forschungsfrage und Hypothesen

<p>Folgt die Aufmerksamkeit des Bundestags dem <b>physischen Klimasignal</b> oder der <b>öffentlichen Aufmerksamkeit</b>?</p>

<div class="hyp">
<div>H1</div><div>Kurzfristige Schwankungen folgen Google Trends stärker als Temperatur und Katastrophen</div>
<div>H2</div><div>Deutsche Signale wirken stärker als globale</div>
<div>H3</div><div>Die Haltung (pro / neutral / contra) unterscheidet sich zwischen Parteien sowie Regierung und Opposition</div>
</div>

<p class="small muted" style="margin-top:22px">Alle Erfolgskriterien haben wir <b>vor</b> den Ergebnissen festgelegt: κ ≥ 0,6 · Macro-F1 ≥ 0,6 und besser als die Baseline · H1/H2 müssen in allen Robustheitschecks halten.</p>

<!-- H1b (Ton über Zeit) war explorativ geplant, haben wir aus Zeitgründen nicht gemacht. -->

---

### Data Understanding

# Ein Text, sechs strukturierte Quellen

<div class="flow">
<div><b>Reden</b>PoliCorp (WP 15–20) + Bundestag Open Data (WP 21, eigener Konverter)</div>
<div class="arrow">+</div>
<div><b>Klimasignal</b>Temperatur DWD &amp; GISTEMP, Katastrophen EM-DAT, Hitzetote RKI</div>
<div class="arrow">+</div>
<div><b>Öffentlichkeit</b>Google Trends „Klimawandel“, zweimal exportiert (r = 0,998)</div>
<div class="arrow">→</div>
<div style="background:#257de0;color:#fff"><b>Monatspanel</b>273 Monate × 10 Gruppen</div>
</div>

<div class="cols4" style="margin-top:30px">
<div class="tile"><b>206.915</b><span>Reden</span></div>
<div class="tile"><b>5,1 Mio.</b><span>Sätze</span></div>
<div class="tile"><b>273</b><span>Monate (2004–2026)</span></div>
<div class="tile"><b>28</b><span>Monate ohne Sitzung → leer, nicht 0</span></div>
</div>

<!-- Join über Monat; Partei = Fraktion am Tag der Rede; Regierung/Opposition über Regierungsdaten. Jeder Download mit Checksumme geloggt. -->

---

### Data Preparation

# Welche Sätze handeln vom Klima?

<div class="cols">
<div>

- Stichwortliste, alle Wörter mit „klima…“ außer z. B. *Klimaanlage*
- **CRISP-DM in echt:** In der ersten Prüfung waren 44 von 50 übersehenen „klima“-Sätzen doch Klima → Regel ergänzt, neu geprüft
- Zweite Prüfung: 210 Sätze, Mensch und Claude unabhängig (κ = 0,72)

</div>
<div>
<div class="tile" style="margin-bottom:16px"><b>64.891</b><span>Klima-Sätze (1,26 %)</span></div>
<div class="tile" style="margin-bottom:16px"><b>98,6 %</b><span>Präzision</span></div>
<div class="tile"><b>84–97 %</b><span>geschätzter Recall</span></div>
</div>
</div>

---

### Modeling · Gold-Standard

# 200 Textfenster, doppelt annotiert

<div class="cols">
<div>

- Fenster = Klima-Satz ± 2 Sätze → **42.081 Fenster**
- 32 Fenster je Fraktion, gewichtet zurück auf alle Fenster
- Beide haben unabhängig gelabelt, 35 Fälle gemeinsam entschieden
- Split 100 Training / 100 Test, nach Label × Partei geschichtet

</div>
<div>
<div class="tile accent" style="margin-bottom:16px"><b>κ = 0,68</b><span>Übereinstimmung (Kriterium ≥ 0,6 erfüllt)</span></div>
<div class="tile"><b>123 · 45 · 32</b><span>pro · neutral · contra</span></div>
<p class="small muted">27 der 32 contra-Fenster stammen von der AfD.</p>
</div>
</div>

---

### Modeling · Stance

# Drei Methoden, gleiche Testdaten

<div class="cols3" style="margin-top:24px">
<div class="tile"><span>1 · Baseline</span><b style="font-size:28px;margin:6px 0">Wortliste + TF-IDF</b><span>Sceptic-/Pro-Begriffe; TF-IDF + logistische Regression auf 100 Fenstern</span></div>
<div class="tile"><span>2 · Embeddings</span><b style="font-size:28px;margin:6px 0">Qwen3-Embedding-4B</b><span>Modell vorab per Benchmark-Regel gewählt, läuft auf dem eigenen Rechner</span></div>
<div class="tile"><span>3 · Sprachmodell</span><b style="font-size:28px;margin:6px 0">gpt-oss-120b</b><span>Zero-shot, unsere Annotationsrichtlinien als Prompt, lokal an der Hochschule</span></div>
</div>

<p class="small muted" style="margin-top:26px">Partei ist nie Input. Gegenprobe: alle Parteinamen aus dem Text entfernt → Embeddings 0,71 → 0,69.</p>

---

### Evaluation · Stance

# Das Sprachmodell gewinnt – vor allem bei contra

<div class="chart">
<div class="crit"><span>Kriterium 0,6</span></div>
<div class="grp"><div class="bars"><div class="bar s1" style="height:27%"><i>0,27</i></div><div class="bar s2" style="height:36%"><i>0,36</i></div><div class="bar s3" style="height:71%"><i>0,71</i></div><div class="bar s4" style="height:80%"><i>0,80</i></div></div><p><b>Macro-F1</b></p></div>
<div class="grp"><div class="bars"><div class="bar s1" style="height:28%"><i>0,28</i></div><div class="bar s2" style="height:73%"><i>0,73</i></div><div class="bar s3" style="height:85%"><i>0,85</i></div><div class="bar s4" style="height:90%"><i>0,90</i></div></div><p>pro</p></div>
<div class="grp"><div class="bars"><div class="bar s1" style="height:41%"><i>0,41</i></div><div class="bar s2" style="height:13%"><i>0,13</i></div><div class="bar s3" style="height:60%"><i>0,60</i></div><div class="bar s4" style="height:49%"><i>0,49</i></div></div><p>neutral</p></div>
<div class="grp"><div class="bars"><div class="bar s1" style="height:12%"><i>0,12</i></div><div class="bar s2" style="height:22%"><i>0,22</i></div><div class="bar s3" style="height:69%"><i>0,69</i></div><div class="bar s4" style="height:88%"><i>0,88</i></div></div><p>contra</p></div>
</div>
<div class="legend"><span><i class="s1"></i>Wortliste</span><span><i class="s2"></i>TF-IDF</span><span><i class="s3"></i>Embeddings</span><span><i class="s4"></i>LLM</span><span style="margin-left:auto">100 Testfenster, ungewichtet <span class="badge">LLM vorläufig</span></span></div>

<!-- Gewichteter Macro-F1 LLM: 0,76 (95 % CI 0,64–0,87). Finale Werte aus #13. -->

---

### Evaluation · Fehleranalyse

# Wo liegt das Modell daneben?

<div class="cols">
<div>

- **13 von 23** neutralen Fenstern → als *pro* gelabelt
- Typisch: Haushalt, Verfahren oder *eine* Maßnahme (Tempolimit, Emissionshandel) – ohne Haltung zum Klimaschutz an sich
- Dieselbe Grenze war auch für uns am schwierigsten: κ neutral = 0,54

</div>
<div>
<div class="tile" style="margin-bottom:16px"><b>pro ↔ contra</b><span>verwechselt das Modell fast nie</span></div>
<div class="tile"><b>13 von 16</b><span>contra-Testfenster sind AfD → contra außerhalb der AfD kaum gemessen</span></div>
</div>
</div>

<!-- Übergabe an Teil 2 nach dieser Folie (ca. Minute 10). -->

---

<!-- _class: divider -->

# Teil 2
## Was treibt die Aufmerksamkeit?

<!-- Teil 2 (Minute 10–20): Zeitreihen, H1–H3, Robustheit, Fazit. -->

---

### Modeling · Zeitreihen

# Drei Kurven, ein gemeinsamer Trend – den müssen wir zuerst entfernen

![h:390](img/attention_drivers.png)

<p class="small muted">Trend (Spline) und Saison (Monats-Dummies) raus · Lags 0–3 · Effekt = Summe der Lags · Newey-West-Fehler</p>

<!-- Ohne Bereinigung korrelieren alle Reihen, weil alle steigen (0,36 bzw. 0,37). Auf die Spitze bei Google Trends im April 2022 achten – kommt gleich wieder. -->

---

### Evaluation · H1

# Der Bundestag folgt eher der Öffentlichkeit

<div class="cols" style="margin-top:20px">
<div>

- Google-Trends-Effekt **0,44**, Temperatur und Katastrophen **≈ 0**
- Aber: **ein einziger Monat** bläht das Intervall auf – die Trends-Spitze im April 2022 (Index 100, sonst nie > 24)
- Spitze interpoliert: fast derselbe Effekt, aber klar signifikant

</div>
<div>
<div class="tile" style="margin-bottom:16px"><b>0,44</b><span>mit Spitze · 95-%-KI [−0,06; 0,94]</span></div>
<div class="tile accent"><b>0,46</b><span>Spitze interpoliert · 95-%-KI [0,38; 0,55]</span></div>
</div>
</div>

<!-- Effekt = Summe der Lags 0–3, standardisiert. Hauptmodell war vorab festgelegt, deshalb berichten wir beide Varianten. Granger (Lag 1): beide Richtungen signifikant (p 0,019 / 0,026) – beide reagieren auf dieselben Ereignisse. -->

---

### Evaluation · H2

# Deutsche Wärme wirkt – nur mit dem April 2022

<div class="cols" style="grid-template-columns: 1.35fr 1fr; gap:30px">
<div><img src="img/08b_heat_weekly.png" style="width:100%; margin-top:10px"><p class="small muted">Klima-Anteil je Sitzungswoche, RKI-Hitzewochen rot: die meisten liegen in der Sommerpause</p></div>
<div>
<div class="tile" style="margin-bottom:14px"><b>0,38</b><span>DE − global, Hauptmodell · KI [0,12; 0,64]</span></div>
<div class="tile" style="margin-bottom:14px"><b>0,24</b><span>DE − global, Spitze interpoliert · KI [−0,03; 0,50]</span></div>
<div class="tile accent"><b>23 von 30</b><span>Hitzeepisoden, danach mehr Klima-Anteil – nur deskriptiv</span></div>
</div>
</div>

<!-- Der deutsche Effekt fängt offenbar einen Teil der öffentlichen Aufmerksamkeit im April 2022 auf. DE- und globale Temperatur korrelieren nach Trendbereinigung nur schwach (r = 0,21), sie verdecken sich also nicht gegenseitig. Bei Hauptthema-Reden ist schon im Hauptmodell der deutsche Effekt selbst nicht signifikant. -->

---

### Evaluation · H3

# Die Haltung ist vor allem eine Parteifrage

<div class="cols" style="grid-template-columns: 1.1fr 1fr">
<div><img src="img/10_stance_party.png" style="height:430px"></div>
<div>
<div class="tile accent" style="margin-bottom:14px"><b>75 %</b><span>contra bei der AfD – überall sonst unter 6 %</span></div>
<div class="tile" style="margin-bottom:14px"><b>V = 0,50</b><span>Unterschied zwischen Parteien</span></div>
<div class="tile"><b>V = 0,25 → 0,05</b><span>Regierung vs. Opposition – fast nur Zusammensetzung der Opposition</span></div>
</div>
</div>

<!-- Test: Permutation ganzer Reden, Cramérs V. CDU/CSU: 4 % contra in Regierung, 10 % in Opposition. -->

---

### Evaluation · Robustheit

# Eine Regel, zwölf Varianten

<div class="cols" style="grid-template-columns: 1.6fr 1fr; gap:30px">
<div><img src="img/09_robustness.png" style="width:100%"></div>
<div>
<div class="tile" style="margin-bottom:14px"><b>5 von 12</b><span>H1 hält – fast nur, wenn die Spitze behandelt ist</span></div>
<div class="tile" style="margin-bottom:14px"><b>6 von 12</b><span>H2 hält – nur, wenn die Spitze drin bleibt</span></div>
<div class="tile accent"><b>nicht gestützt</b><span>H1 und H2 nach der vorab vereinbarten Regel</span></div>
</div>
</div>

<!-- Regel: Hypothese zählt nur, wenn sie in allen Robustheitsprüfungen hält. Werte für Klima-Sätze; bei Hauptthema-Reden H1 4 von 12, H2 0 von 12. Ausnahme bei H1: Trends-Thema „Klima“ zeigt keinen Effekt (0,11). -->

---

### Evaluation · Grenzen

# Was offen bleibt

- Monatsdaten sind grob – Ereignisse dauern nur Tage
- Zeitliche Reihenfolge ≠ Ursache: Bundestag und Öffentlichkeit reagieren oft auf dasselbe Ereignis
- Ein Ausreißer-Monat entscheidet über beide Zeitreihen-Hypothesen
- contra fast nur an AfD-Fenstern validiert
- Das LLM überschätzt den pro-Anteil leicht

---

### Fazit

# Heat Without Debate?

<div class="cols3" style="margin-top:24px">
<div class="tile"><span>Aufmerksamkeit</span><b style="font-size:26px;margin-top:6px">folgt eher der Öffentlichkeit als dem Klima – nach strenger Regel aber nicht gestützt</b></div>
<div class="tile"><span>Hitze</span><b style="font-size:26px;margin-top:6px">hat keinen stabilen eigenen Effekt – und fällt meist in die Sommerpause</b></div>
<div class="tile"><span>Haltung</span><b style="font-size:26px;margin-top:6px">ist eine Parteifrage; das lokale LLM ist die beste der drei Methoden</b></div>
</div>

<p class="small muted" style="margin-top:30px">Deployment: reproduzierbare Pipeline, Projektseite mit allen Monatsreihen, Stance-Labels für alle 42.081 Fenster.</p>

---

<!-- _class: title -->

# Danke!
## Fragen?

<p class="muted small">Code, Daten-Log und Ergebnisse: öffentliches Projekt-Repository · Projektseite auf GitHub Pages</p>
