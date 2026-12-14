---
marp: true
paginate: true
title: Heat Without Debate?
lang: de
style: |
  /* Streifen tokens (config/design.yaml): ink #111111 / #5c5c5c, muted #8a8a8a, surface_2 #f4f4f4,
     axis #bdbdbd, radius 4; accent = Bundestag #5b4bc4; stance pro #2166ac, contra #b2182b */
  section {
    font-family: "IBM Plex Sans", "Helvetica Neue", Arial, sans-serif;
    background: #ffffff; color: #111111;
    padding: 56px 72px 48px; font-size: 26px; line-height: 1.4;
    justify-content: flex-start;
  }
  h1 { font-size: 44px; font-weight: 600; color: #111111; margin: 0 0 6px; letter-spacing: -0.3px; }
  h2 { font-size: 26px; font-weight: 400; color: #5c5c5c; margin: 0 0 28px; }
  h3 { font-size: 20px; font-weight: 600; color: #5b4bc4; text-transform: uppercase; letter-spacing: 1.5px; margin: 0 0 8px; }
  strong { color: #111111; font-weight: 600; }
  ul { margin: 0; padding-left: 1.1em; } li { margin: 6px 0; }
  li::marker { color: #5b4bc4; }
  section::after { color: #8a8a8a; font-size: 16px; }
  header { color: #8a8a8a; font-size: 16px; }
  img { display: block; margin: 0 auto; }
  .muted { color: #5c5c5c; } .small { font-size: 19px; }
  .cols { display: grid; grid-template-columns: 1fr 1fr; gap: 40px; align-items: start; }
  .cols3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; }
  .cols4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; }
  .tile { background: #f4f4f4; border-radius: 4px; padding: 18px 22px; border-left: 4px solid #bdbdbd; }
  .tile b { display: block; font-size: 40px; font-weight: 600; line-height: 1.1; color: #111111; }
  .tile span { color: #5c5c5c; font-size: 18px; }
  .tile.accent { background: #5b4bc4; border-left-color: #2e2370; } .tile.accent b, .tile.accent span { color: #ffffff; }
  .tile.pro { border-left-color: #2166ac; } .tile.contra { border-left-color: #b2182b; }
  .tile.contra b { color: #b2182b; }
  .hyp { display: grid; grid-template-columns: 70px 1fr; gap: 6px 14px; margin: 10px 0; }
  .hyp div:nth-child(odd) { font-weight: 600; color: #5b4bc4; }
  .flow { display: flex; gap: 10px; align-items: stretch; margin-top: 10px; }
  .flow div { flex: 1; background: #f4f4f4; border-radius: 4px; padding: 14px; font-size: 19px; }
  .flow div b { display: block; font-size: 21px; font-weight: 600; margin-bottom: 4px; }
  .arrow { flex: 0 0 auto !important; background: none !important; padding: 14px 0 !important; color: #8a8a8a; font-size: 28px !important; }
  img.stripes { position: absolute; left: 0; bottom: 0; width: 100%; height: 56px; }
  section.title { background: #111111; color: #f2f2f2; justify-content: center; }
  section.title h1 { color: #ffffff; font-size: 64px; } section.title h2 { color: #a8a8a8; }
  section.title::after { display: none; }
  section.divider { background: #5b4bc4; color: #ffffff; justify-content: center; }
  section.divider h1 { color: #ffffff; } section.divider h2 { color: #c4bbf6; }
---

<!-- _class: title -->

# Heat Without Debate?
## Parlamentarische Aufmerksamkeit für den Klimawandel im Deutschen Bundestag, 2004–2026

<p class="muted small">NLP-Projekt · 18. Dezember 2026</p>

<!-- Teil 1 (Minute 0–10). Einstieg mit der Hitze-Zahl auf der nächsten Folie. -->


<img class="stripes" src="img/07c_warming_stripes.png" alt="Warming Stripes 2004–2026">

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
<div style="background:#5b4bc4;color:#fff"><b>Monatspanel</b>273 Monate × 10 Gruppen</div>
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

# LLM und Embeddings bestehen die Kriterien

![w:1130](img/03d_f1.png)

<div class="cols3" style="margin-top:14px">
<div class="tile"><b>0,76</b><span>LLM · Macro-F1 [0,64; 0,87]</span></div>
<div class="tile"><b>0,72</b><span>Embeddings · Macro-F1 [0,59; 0,83]</span></div>
<div class="tile"><b>+0,04</b><span>LLM vor Embeddings – Intervall [−0,10; 0,18] schließt 0 ein</span></div>
</div>

<!-- Gewichtet auf alle Fenster, 100 Testfenster, 95-%-Bootstrap. Wortliste 0,26 und TF-IDF 0,39 verfehlen das Kriterium. Für das Panel nehmen wir das LLM: höherer contra-F1 (0,88 vs. 0,63), keine Trainingsdaten nötig, kein signifikanter Unterschied. -->

---

### Evaluation · Fehleranalyse

# Wo liegt das Modell daneben?

<div class="cols">
<div>

- **13 von 23** neutralen Fenstern → als *pro* gelabelt
- Häufigster Fehler: Klima wird **nur erwähnt** (8 von 16 Fehlern) – Haushalt, Verfahren oder *eine* Maßnahme ohne Haltung zum Klimaschutz an sich
- Dieselbe Grenze war auch für uns am schwierigsten: κ neutral = 0,54

</div>
<div>
<div class="tile pro" style="margin-bottom:16px"><b>pro ↔ contra</b><span>verwechselt das Modell fast nie</span></div>
<div class="tile contra"><b>13 von 16</b><span>contra-Testfenster sind AfD → contra außerhalb der AfD kaum gemessen</span></div>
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
<div class="tile contra" style="margin-bottom:14px"><b>75 %</b><span>contra bei der AfD – überall sonst unter 6 %</span></div>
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
<div class="tile"><span>Haltung</span><b style="font-size:26px;margin-top:6px">ist eine Parteifrage – nur die AfD argumentiert überwiegend contra</b></div>
</div>

<p class="small muted" style="margin-top:30px">Deployment: reproduzierbare Pipeline, Projektseite mit allen Monatsreihen, Stance-Labels für alle 42.081 Fenster.</p>

---

<!-- _class: title -->

# Danke!
## Fragen?

<p class="muted small">Code, Daten-Log und Ergebnisse: öffentliches Projekt-Repository · Projektseite auf GitHub Pages</p>

<img class="stripes" src="img/07c_warming_stripes.png" alt="Warming Stripes 2004–2026">
