---
marp: true
paginate: true
title: Heat without debate?
lang: de
size: 16:9
style: |
  /* Design system "Streifen" (config/design.yaml): ink #111111 / #5c5c5c, muted #8a8a8a, grid #e6e6e6,
     accent Bundestag #5b4bc4, stance pro #2166ac / contra #b2182b, warming stripes 2004-2026.
     Canvas 1280 x 720. Needs HTML enabled (VS Code: setting "markdown.marp.html": "all"; CLI: --html).
     Copy of presentation_ds.md with axes on every chart; figures from slides/make_figures_fd.py in img/fd/. */
  section {
    font-family: "IBM Plex Sans", "Helvetica Neue", Arial, sans-serif; font-variant-numeric: tabular-nums;
    background: #fff; color: #111; padding: 0; font-size: 24px; line-height: 1.35;
  }
  section::after { content: attr(data-marpit-pagination); position: absolute; right: 20px; bottom: 18px; top: auto; left: auto; padding: 2px 6px; border-radius: 3px; background: rgba(255,255,255,.85); font-size: 14px; color: #5c5c5c; font-weight: 600; }
  .t { position: absolute; left: 64px; top: 100px; width: 740px; }
  .t.wide { width: 1152px; }
  h1, .quote, .cap, .question, .s { text-wrap: balance; }
  .nw { white-space: nowrap; }
  h1 { font-size: 40px; line-height: 1.12; font-weight: 600; letter-spacing: -0.4px; margin: 0; color: #111; }
  .cap { font-size: 18px; color: #5c5c5c; margin-top: 8px; }
  .big { font-size: 124px; font-weight: 600; line-height: 1; letter-spacing: -2px; margin-top: 44px; }
  .pair { display: flex; align-items: baseline; gap: 18px; margin-top: 38px; }
  .pair b { font-size: 44px; font-weight: 600; }
  .pair .arrow { color: #8a8a8a; font-size: 28px; }
  .accent { color: #5b4bc4; }
  .credit { position: absolute; bottom: 24px; font-size: 11px; color: #8a8a8a; }
  /* photo column on the right third */
  .col { position: absolute; right: 0; top: 52px; width: 427px; height: 668px; background-size: cover; }
  /* head row (0-52 px), the same on every slide: warming stripes up to the current slide (--p), chapters below */
  .bar { position: absolute; left: 0; top: 0; width: 1280px; height: 9px;
         background: url(img/stripes.svg) 0 0 / 1280px 9px no-repeat; }
  .bar::after { content: ""; position: absolute; top: 0; bottom: 0; left: var(--p); right: 0; background: #ececec; }
  .chapters { position: absolute; top: 18px; left: 0; width: 1280px; height: 20px; font-size: 15px; color: #a3a3a3; }
  .chapters { display: flex; justify-content: space-between; box-sizing: border-box; padding: 0 72px 0 64px; }
  .chapters span { white-space: nowrap; }
  section.c1 .chapters span:nth-child(1), section.c2 .chapters span:nth-child(2), section.c3 .chapters span:nth-child(3),
  section.c4 .chapters span:nth-child(4), section.c5 .chapters span:nth-child(5) { color: #111; font-weight: 600; }
  /* title slide: the full stripes as a field */
  .field { position: absolute; left: 0; right: 0; bottom: 0; height: 300px; background: url(img/stripes_100.svg) 0 0 / 100% 100%; }
  .window { position: absolute; left: 77%; right: 0; bottom: 300px; height: 10px; border-left: 2px solid #111; border-top: 2px solid #111; }
  .window span { position: absolute; left: 12px; top: -30px; font-size: 15px; color: #111; white-space: nowrap; }
  .field-years { position: absolute; left: 24px; right: 24px; bottom: 312px; display: flex; justify-content: space-between; font-size: 15px; color: #5c5c5c; }
  .kicker { font-size: 18px; color: #5c5c5c; }
  .title-main { font-size: 76px; font-weight: 600; letter-spacing: -1.2px; line-height: 1.02; margin-top: 18px; }
  .question { font-size: 30px; color: #111; margin-top: 22px; }
  .fig { position: absolute; left: 40px; right: 40px; }
  .credits { position: absolute; left: 64px; top: 292px; font-size: 18px; color: #5c5c5c; line-height: 1.5; }
  .credits b { color: #111; font-weight: 600; }
  .logo { position: absolute; right: 64px; top: 52px; width: 170px; }
  /* effect rows: dot with 95 % interval on a signed scale */
  .fx { position: absolute; }
  .fxrow { position: relative; height: 66px; }
  .fxname { position: absolute; left: 0; top: 14px; width: 250px; font-size: 21px; line-height: 1.2; }
  .fxname small { display: block; font-size: 15px; color: #8a8a8a; }
  .fxtrack { position: absolute; left: 270px; right: 0; top: 0; height: 66px; }
  .fxci { position: absolute; top: 30px; height: 6px; }
  .fxdot { position: absolute; top: 22px; width: 22px; height: 22px; margin-left: -11px; border-radius: 50%; }
  .fxval { position: absolute; top: 16px; font-size: 20px; font-weight: 600; white-space: nowrap; }
  .zero { position: absolute; top: -8px; bottom: -8px; border-left: 2px solid #111; }
  /* axes drawn in HTML: tick row with labels, axis title, grid line, y tick label */
  .xaxis { position: absolute; height: 22px; border-top: 1px solid #bdbdbd; font-size: 15px; color: #8a8a8a; }
  .xaxis span { position: absolute; top: 4px; transform: translateX(-50%); white-space: nowrap; }
  .atitle { position: absolute; font-size: 16px; color: #5c5c5c; }
  .gl { position: absolute; border-top: 1px solid #e6e6e6; }
  .yl { position: absolute; text-align: right; font-size: 15px; color: #8a8a8a; }
  /* robustness: one row per variant, check marks for H1 / H2 */
  .rob { position: absolute; left: 64px; top: 222px; width: 780px; font-size: 17px; }
  .rob .r { display: grid; grid-template-columns: 34px 1fr 64px 64px; height: 30px; align-items: center; border-top: 1px solid #e6e6e6; }
  .rob .r.h { border-top: 0; font-size: 15px; color: #8a8a8a; }
  .rob .r.sp { background: #efedfa; }
  .rob .r.sum { border-top: 2px solid #111; font-weight: 600; }
  .rob .i { color: #8a8a8a; font-size: 15px; padding-left: 6px; }
  .rob .c { text-align: center; }
  .rob .y { text-align: center; color: #5b4bc4; font-weight: 600; }
  .rob .n { text-align: center; color: #bdbdbd; }
  /* stacked stance bars per party */
  .sb { display: grid; grid-template-columns: 120px 1fr 72px; column-gap: 16px; align-items: center; height: 40px; font-size: 19px; }
  .sb .track { display: flex; height: 24px; }
  .sb .num { font-weight: 600; text-align: right; }
  /* verdicts */
  .vd { display: grid; grid-template-columns: 70px 260px 1fr; column-gap: 20px; font-size: 22px; padding: 12px 0; border-top: 1px solid #e6e6e6; }
  /* photo treatments: background, faded towards the text; inset */
  .bg { position: absolute; left: 0; right: 0; top: 52px; bottom: 0; background-size: cover; }
  .bg.right { left: 560px; }
  .bg.right::after { background: linear-gradient(90deg, #fff 0%, #fff 24%, rgba(255,255,255,.7) 30%, rgba(255,255,255,0) 42%); }
  .bg::after { content: ""; position: absolute; inset: 0; background: linear-gradient(90deg, #fff 0%, #fff 38%, rgba(255,255,255,.72) 62%, rgba(255,255,255,.15) 100%); }
  .inset { position: absolute; background-size: cover; }
  .terms { font-size: 22px; line-height: 1.6; color: #5b4bc4; }
    s { color: #8a8a8a; }
  /* sentences from the protocols */
  .quote { font-size: 34px; line-height: 1.3; font-weight: 400; }
  .quote mark { background: none; color: #5b4bc4; font-weight: 600; }
  .src { font-size: 17px; color: #5c5c5c; margin-top: 10px; }
  .stat b { display: block; font-size: 56px; font-weight: 600; letter-spacing: -1px; line-height: 1; }
  .stat span { display: block; font-size: 19px; color: #5c5c5c; margin-top: 8px; }
  /* three voices: gold labels */
  .voice { position: absolute; left: 64px; width: 1152px; display: grid; grid-template-columns: 150px 1fr; column-gap: 24px; }
  .voice .lab { font-size: 22px; font-weight: 600; padding-top: 6px; border-top: 6px solid; }
  .voice .s { font-size: 27px; line-height: 1.3; padding-top: 6px; }
  .voice .s small { display: block; font-size: 16px; color: #5c5c5c; margin-top: 6px; }
  /* dot plot with intervals */
  .dots { position: absolute; left: 64px; top: 250px; width: 1152px; }
  .drow { position: relative; height: 82px; }
  .dname { position: absolute; left: 0; top: 8px; width: 270px; font-size: 24px; }
  .dname small { display: block; font-size: 16px; line-height: 1.25; color: #5c5c5c; margin-top: 2px; }
  .gsteps { position: absolute; left: 64px; right: 64px; top: 606px; display: flex; align-items: center; gap: 10px; font-size: 19px; color: #111; border-top: 1px solid #e6e6e6; padding-top: 14px; }
  .gsteps span { white-space: nowrap; }
  .gsteps i { font-style: normal; color: #8a8a8a; }
  .dtrack { position: absolute; left: 290px; right: 90px; top: 0; height: 82px; }
  .dci { position: absolute; top: 37px; height: 6px; background: #c9c3ee; }
  .ddot { position: absolute; top: 28px; width: 24px; height: 24px; margin-left: -12px; border-radius: 50%; background: #5b4bc4; }
  .dval { position: absolute; top: 18px; font-size: 24px; font-weight: 600; margin-left: 22px; }
  .dline { position: absolute; top: -12px; bottom: -36px; border-left: 2px dashed #111; }
  .dline span { position: absolute; bottom: -4px; left: 8px; font-size: 16px; white-space: nowrap; }
  .daxis { position: absolute; left: 354px; right: 154px; top: 588px; height: 22px; font-size: 15px; color: #8a8a8a; }
  .daxis span { position: absolute; transform: translateX(-50%); }
  .tag { display: inline-block; font-size: 18px; font-weight: 600; padding: 4px 12px; border-radius: 4px; color: #fff; margin-right: 10px; }
  /* hot days: bars 2004-2026 */
  .hd { position: absolute; left: 64px; top: 236px; width: 700px; height: 440px; display: flex; align-items: flex-end; gap: 2px; }
  .hd-col { flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; }
  .hd-bar { width: 100%; }
  .hd-val { font-size: 26px; font-weight: 600; margin-bottom: 6px; white-space: nowrap; overflow: visible; width: 0; display: flex; justify-content: center; }
  .hd-yr { font-size: 15px; color: #5c5c5c; height: 22px; margin-top: 8px; white-space: nowrap; width: 0; display: flex; justify-content: center; }
  /* tiles: German monthly anomaly, one row per year */
  .tiles { position: absolute; top: 250px; display: grid; grid-template-columns: auto auto; grid-auto-rows: 35.25px; column-gap: 20px; }
  .tiles .yr { font-size: 15px; color: #8a8a8a; line-height: 32px; }
  .tiles img { width: 420px; grid-row: span 5; }
  .tiles .mh { display: flex; width: 420px; align-items: flex-end; padding-bottom: 4px; box-sizing: border-box; font-size: 13px; color: #8a8a8a; }
  .tiles .mh span { width: 35.27px; text-align: center; }
  .count { position: absolute; top: 460px; }
  .count b { font-size: 72px; font-weight: 600; letter-spacing: -1px; line-height: 1; }
  .count span { font-size: 28px; color: #5c5c5c; }
  /* split photo: two explanations */
  .half { position: absolute; top: 262px; width: 568px; height: 336px; background-size: cover; }
  .half-cap { position: absolute; top: 612px; width: 568px; font-size: 22px; }
  .half-cap b { font-weight: 600; }
  .half-cap span { color: #5c5c5c; }
  /* hypotheses */
  .hyp { position: absolute; left: 64px; top: 238px; width: 1152px; border-collapse: collapse; }
  section table.hyp, .hyp tr, .hyp td { background: transparent !important; border: 0; }
  .hyp td { padding: 16px 0; border-top: 1px solid #e6e6e6 !important; vertical-align: baseline; font-size: 24px; }
  .hyp td:first-child { width: 96px; color: #5b4bc4; font-weight: 600; }
  .hyp td:last-child { width: 380px; color: #5c5c5c; font-size: 19px; padding-left: 32px; }
---

<!-- _class: title -->
<!-- _paginate: false -->

<img class="logo" src="img/dhbw_ravensburg.png">
<div class="t wide" style="top:56px">
<div class="kicker">18. Dezember 2026</div>
<div class="title-main">Heat without debate?</div>
<div class="question">Wann spricht der Bundestag über das Klima, und wie?</div>
</div>
<div class="credits"><b>Florian Dittmann, David Stührmann</b><br>Natural Language Processing, Kurs WDS224, bei Dr. Oliver Sampson</div>
<div class="field-years"><span>1927</span></div>
<div class="window"><span>unser Zeitraum 2004–2026</span></div>
<div class="field"></div>

---

<!-- _class: c1 -->

<div class="bar" style="--p:8.7%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t" style="top:96px">
<h1>Zweitwärmster Juni seit 2004, aber nur halb so viel Klima im Bundestag wie im Mai</h1>
<div class="big">+3,0&nbsp;°C</div>
<div class="cap">Juni 2026 in Deutschland, gegenüber dem Mittel 1991–2020 (DWD)</div>
<div class="pair"><b>2,22&nbsp;%</b><span class="arrow">→</span><b class="accent">1,22&nbsp;%</b></div>
<div class="cap">Anteil der Klima-Sätze an allen Sätzen im Plenum, Mai und Juni 2026</div>
</div>
<div class="col" style="background-image:url(img/photos/apotheke_44grad_2026.jpg); background-position:30% 50%"></div>
<div class="credit" style="right:443px">Paris, 26. Juni 2026. Foto: FreCha, CC BY-SA 4.0</div>

---

<!-- _class: c1 -->

<div class="bar" style="--p:13.0%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t" style="top:96px">
<h1>2026 gab es in Deutschland 24,4 heiße Tage</h1>
</div>
<div class="atitle" style="left:64px; top:208px">Heiße Tage pro Jahr</div>
<div class="gl" style="left:110px; width:654px; top:257px"></div><div class="yl" style="left:64px; width:38px; top:247px">25</div>
<div class="gl" style="left:110px; width:654px; top:335px"></div><div class="yl" style="left:64px; width:38px; top:325px">20</div>
<div class="gl" style="left:110px; width:654px; top:412px"></div><div class="yl" style="left:64px; width:38px; top:402px">15</div>
<div class="gl" style="left:110px; width:654px; top:490px"></div><div class="yl" style="left:64px; width:38px; top:480px">10</div>
<div class="gl" style="left:110px; width:654px; top:568px"></div><div class="yl" style="left:64px; width:38px; top:558px">5</div>
<div class="gl" style="left:110px; width:654px; top:646px; border-color:#bdbdbd"></div><div class="yl" style="left:64px; width:38px; top:636px">0</div>
<div class="atitle" style="left:804px; top:653px; font-size:15px">Jahr</div>
<div class="hd" style="left:110px; width:654px"><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:47px;background:#fcdcd0"></div><div class="hd-yr">1951</div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:123px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:79px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:39px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:14px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:9px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:107px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:25px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:88px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:20px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:62px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:36px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:70px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:155px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:18px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:41px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:62px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:37px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:103px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:31px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:110px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:73px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:90px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:43px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:103px;background:#fcdcd0"></div><div class="hd-yr">1975</div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:159px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:19px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:29px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:36px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:23px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:34px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:102px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:155px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:51px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:41px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:67px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:26px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:33px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:73px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:92px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:82px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:150px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:29px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:253px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:164px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:47px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:80px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:110px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:80px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:88px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:115px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:97px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:296px;background:#fcdcd0"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:73px;background:#fc9272"></div><div class="hd-yr">2004</div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:118px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:223px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:75px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:113px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:71px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:166px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:66px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:119px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:163px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:96px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:274px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:143px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:106px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:317px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:264px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:177px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:71px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:269px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:179px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:195px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val"></div><div class="hd-bar" style="height:173px;background:#fc9272"></div><div class="hd-yr"></div></div><div class="hd-col"><div class="hd-val">24,4</div><div class="hd-bar" style="height:380px;background:#a50f15"></div><div class="hd-yr">2026</div></div></div>
<div class="col" style="background-image:url(img/photos/berlin_hitze_2026.jpg); background-position:38% 50%"></div>
<div class="credit" style="left:64px">Heiße Tage: Höchsttemperatur ab 30&nbsp;°C, Mittel über die Fläche Deutschlands (DWD, über Umweltbundesamt, Stand 26.11.2026)</div>
<div class="credit" style="left:64px; bottom:8px">Foto: Brandenburger Tor, Berlin, 28. Juni 2026. Roy Zuo, CC BY-SA 4.0</div>

---

<!-- _class: c1 -->

<div class="bar" style="--p:17.4%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:96px">
<h1>Seit 2022 waren 49 von 57 Monaten wärmer als normal</h1>
</div>
<div class="tiles" style="left:64px; top:215px"><span class="yr">Jahr</span><div class="mh"><span>Jan</span><span>Feb</span><span>Mär</span><span>Apr</span><span>Mai</span><span>Jun</span><span>Jul</span><span>Aug</span><span>Sep</span><span>Okt</span><span>Nov</span><span>Dez</span></div><span class="yr">2004</span><img src="img/months_2004.svg"><span class="yr">2005</span><span class="yr">2006</span><span class="yr">2007</span><span class="yr">2008</span></div>
<div class="tiles" style="left:700px; top:215px"><span class="yr">Jahr</span><div class="mh"><span>Jan</span><span>Feb</span><span>Mär</span><span>Apr</span><span>Mai</span><span>Jun</span><span>Jul</span><span>Aug</span><span>Sep</span><span>Okt</span><span>Nov</span><span>Dez</span></div><span class="yr">2022</span><img src="img/months_2022.svg"><span class="yr">2023</span><span class="yr">2024</span><span class="yr">2025</span><span class="yr">2026</span></div>
<div class="count" style="left:116px"><b>27</b> <span>von 60</span></div>
<div class="count" style="left:752px"><b class="accent" style="color:#cb181d">49</b> <span>von 57</span></div>
<div style="position:absolute; left:64px; top:580px; display:flex; align-items:center; gap:12px; font-size:15px; color:#5c5c5c">Abweichung vom Mittel 1991–2020:<span>−3&nbsp;°C</span><span style="display:inline-block; width:260px; height:12px; background:linear-gradient(90deg,#08306b,#2171b5,#6baed6,#c6dbef,#fee0d2,#fc9272,#ef3b2c,#a50f15,#67000d)"></span><span>+3&nbsp;°C</span></div>
<div class="credit" style="left:64px">Ein Feld je Monat: Abweichung vom Mittel 1991–2020 desselben Kalendermonats, Deutschland (DWD). Rot wärmer, blau kälter. 2026 bis September.</div>

---

<!-- _class: c1 -->

<div class="bar" style="--p:21.7%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:96px">
<h1>Der Klima-Anteil springt 2007 und 2019 hoch und fällt wieder</h1>
</div>
<img class="fig" style="top:196px; width:1200px" src="img/fd/fig_share_years.svg">
<div class="credit" style="left:64px">Klima-Sätze je Jahr an allen Sätzen im Plenum, 2026 bis September. Farbband: globale Temperaturabweichung je Jahr (GISTEMP), Warming Stripes nach Ed Hawkins</div>

---

<!-- _class: c1 -->

<div class="bar" style="--p:26.1%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:96px">
<h1>Forschungsfrage: Folgt der Bundestag dem Klimasignal oder der öffentlichen Aufmerksamkeit?</h1>
</div>
<div class="half" style="left:64px; background-image:url(img/photos/gredos_2026.jpg); background-position:50% 50%"></div>
<div class="half" style="left:648px; background-image:url(img/photos/fff_reichstag_2019.jpg); background-position:50% 20%"></div>
<div class="half-cap" style="left:64px"><b>Physikalisches Signal</b> <span>Temperatur, Wetterkatastrophen</span></div>
<div class="half-cap" style="left:648px"><b>Öffentliche Aufmerksamkeit</b> <span>Google-Suchen</span></div>
<div class="credit" style="left:64px">Links: Rauchwolke über der Sierra de Gredos, Spanien, Juli 2026. Foto: Df, CC BY-SA 4.0. Rechts: Fridays for Future, Berlin, 15. März 2019. Foto: Leonhard Lenz, CC0</div>

---

<!-- _class: c1 -->

<div class="bar" style="--p:30.4%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>
<div class="bg right" style="background-image:url(img/photos/plenarsaal_2022.jpg); background-position:100% 50%"></div>

<div class="t" style="top:150px; width:640px">
<h1>Erweiterung: Wie unterscheiden sich die Parteien in ihrer Haltung?</h1>
<div style="margin-top:56px; font-size:26px; line-height:1.7">
<div><b style="color:#2166ac">pro</b> <span style="color:#5c5c5c">für Klimaschutzmaßnahmen</span></div>
<div><b style="color:#5c5c5c">neutral</b> <span style="color:#5c5c5c">erwähnt, ohne Position</span></div>
<div><b style="color:#b2182b">contra</b> <span style="color:#5c5c5c">skeptisch oder ablehnend</span></div>
</div>
</div>
<div class="credit" style="left:64px">Plenarsaal des Bundestags, 21. April 2022. Foto: Gerd Eichmann, CC BY 4.0</div>

---

<!-- _class: c1 -->

<div class="bar" style="--p:34.8%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:96px">
<h1>Vier Hypothesen, festgelegt vor dem ersten Ergebnis</h1>
</div>
<table class="hyp" style="top:214px">
<tr><td>H1</td><td>Der Bundestag folgt kurzfristig eher den Google-Suchen als Temperatur und Katastrophen</td><td>Suchen signifikant und stärker als das physikalische Signal</td></tr>
<tr><td>H1b</td><td>Auch der Anteil der Pro-Klimaschutz-Passagen folgt diesen Signalen</td><td>explorativ, nur wenn die Haltung messbar ist</td></tr>
<tr><td>H2</td><td>Deutsche Signale wirken stärker als globale</td><td>DWD gegen weltweite Temperatur, Katastrophen in Deutschland gegen weltweit</td></tr>
<tr><td>H3</td><td>Die Haltung zum Klimaschutz trennt Parteien sowie Regierung und Opposition</td><td>drei Methoden, die beste mit Makro-F1 ≥ 0,6</td></tr>
</table>
<div style="position:absolute; left:64px; top:632px; width:1152px; padding-top:14px; border-top:1px solid #e6e6e6; font-size:20px; color:#5c5c5c">H1 und H2 gelten nur, wenn sie in allen <b style="color:#111">12 Robustheitsprüfungen</b> halten (Liste im Backup).</div>

---

<!-- _class: c2 -->

<div class="bar" style="--p:39.1%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:96px">
<h1>206.915 Reden aus 273 Monaten neben Suchen, Temperatur und Katastrophen</h1>
</div>
<img class="fig" style="left:52px; top:196px; width:780px" src="img/fd/fig_series.svg">
<div class="inset" style="left:876px; top:214px; width:340px; height:420px; background-image:url(img/photos/altenahr_2021.jpg); background-position:50% 50%"></div>
<div class="credit" style="left:876px; top:642px; width:340px">Altenahr nach der Flut, Juli 2021. Foto: Bettina Vier, CC BY-SA 4.0</div>
<div class="credit" style="left:64px">Monatswerte 2004 bis September 2026. Reden: GermaParl (15.–20. Wahlperiode) und Open Data des Bundestags (21.). 28 Monate ohne Sitzung bleiben leer.</div>

---

<!-- _class: c2 -->

<div class="bar" style="--p:43.5%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:96px">
<h1>Ein Wortfilter findet 64.891 Klima-Sätze, 98,6&nbsp;% davon sind Treffer</h1>
</div>
<div style="position:absolute; left:64px; top:250px; width:740px">
<div class="terms"><span style="display:inline-block; margin-right:22px; white-space:nowrap">klimawandel</span><span style="display:inline-block; margin-right:22px; white-space:nowrap">klimaschutz</span><span style="display:inline-block; margin-right:22px; white-space:nowrap">erderwärmung</span><span style="display:inline-block; margin-right:22px; white-space:nowrap">treibhausgas</span><span style="display:inline-block; margin-right:22px; white-space:nowrap">co2</span><span style="display:inline-block; margin-right:22px; white-space:nowrap">pariser abkommen</span><span style="display:inline-block; margin-right:22px; white-space:nowrap">kyoto</span><span style="display:inline-block; margin-right:22px; white-space:nowrap">ipcc</span><span style="display:inline-block; margin-right:22px; white-space:nowrap">1,5 grad</span><span style="display:inline-block; margin-right:22px; white-space:nowrap">emissionshandel</span><span style="display:inline-block; margin-right:22px; white-space:nowrap">extremwetter</span><span style="display:inline-block; margin-right:22px; white-space:nowrap">fridays for future</span></div>
<div style="font-size:19px; color:#5c5c5c; margin-top:14px">50 Kernbegriffe und jedes Wort, das mit klima beginnt, etwa Klimageld.<br><span class="nw">Nicht gezählt: <s>Klimaanlage</s>, <s>politisches Klima</s></span></div>
<div class="quote" style="font-size:28px; margin-top:44px">„<mark>Klimawandel</mark> ist eine Frage der Zerstörung von Heimat, der Zerstörung von Lebensgrundlagen.“</div>
<div class="src">CDU/CSU, 2011</div>
</div>
<div style="position:absolute; left:880px; top:250px; width:336px; display:grid; row-gap:30px">
<div class="stat"><b>1,26&nbsp;%</b><span>aller 5,1&nbsp;Mio. Sätze sind Klima-Sätze</span></div>
<div class="stat"><b>98,6&nbsp;%</b><span>Präzision, 140 Stichproben-Sätze von Hand geprüft</span></div>
<div class="stat"><b>96,6&nbsp;%</b><span>geschätzter Recall</span></div>
</div>

---

<!-- _class: c3 -->

<div class="bar" style="--p:47.8%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:96px">
<h1>200 Ausschnitte, unabhängig doppelt gelabelt: κ = 0,68</h1>
</div>
<div class="voice" style="top:232px"><div class="lab" style="border-color:#2166ac; color:#2166ac">pro<br><small style="font-weight:400;color:#5c5c5c;font-size:16px">123 Ausschnitte</small></div><div class="s">„Die größte Gefahr für Wälder, Arten und Ernten ist der <b>Klimawandel</b> und doch nicht das Windrad am Horizont.“<small>DIE LINKE, 2025</small></div></div>
<div class="voice" style="top:352px"><div class="lab" style="border-color:#bdbdbd; color:#5c5c5c">neutral<br><small style="font-weight:400;color:#5c5c5c;font-size:16px">45 Ausschnitte</small></div><div class="s">„Vor über 30 Jahren beauftragte Shell eigene Wissenschaftler, um zu klären, ob der <b>Klimawandel</b> real ist.“<small>DIE LINKE, 2024</small></div></div>
<div class="voice" style="top:472px"><div class="lab" style="border-color:#b2182b; color:#b2182b">contra<br><small style="font-weight:400;color:#5c5c5c;font-size:16px">32 Ausschnitte</small></div><div class="s">„Der Generalangriff auf die wirtschaftliche Freiheit findet im Übrigen auch unter dem Tarnbegriff ‚<b>Klimaschutz</b>‘ statt.“<small>AfD, 2019</small></div></div>
<div class="gsteps"><span>42.081 Ausschnitte</span><i>→</i><span>je 32 aus 6 Fraktionen + 8</span><i>→</i><span>200 gezogen</span><i>→</i><span>2 Personen, unabhängig</span><i>→</i><span>κ = 0,68</span><i>→</i><span>100 Training | 100 Test</span></div>
<div class="credit" style="left:64px">Ein Ausschnitt: Treffer-Satz ± 2 Sätze. Gelabelt wird die Haltung zu Klimaschutzmaßnahmen. Gewichte rechnen die Ziehung auf alle Ausschnitte zurück.</div>

---

<!-- _class: c3 -->

<div class="bar" style="--p:52.2%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:96px">
<h1>Sprachmodell und Embeddings erkennen die Haltung, Wortliste und TF-IDF nicht</h1>
</div>
<div class="dots"><div class="drow"><div class="dname">Sprachmodell<small>gpt-oss-120b, liest nur unsere Annotationsregeln, kein Training</small></div><div class="dtrack"><div class="dci" style="left:64.0%;width:23.0%"></div><div class="ddot" style="left:75.7%"></div><div class="dval" style="left:87.0%">0,76</div></div></div><div class="drow"><div class="dname">Embeddings<small>Qwen3: Bedeutung als Vektor, darauf logistische Regression</small></div><div class="dtrack"><div class="dci" style="left:59.0%;width:24.0%"></div><div class="ddot" style="left:72.2%"></div><div class="dval" style="left:83.0%">0,72</div></div></div><div class="drow" style="opacity:.45"><div class="dname">TF-IDF<small>gewichtet typische Wörter, darauf logistische Regression</small></div><div class="dtrack"><div class="dci" style="left:28.0%;width:23.0%"></div><div class="ddot" style="left:39.3%"></div><div class="dval" style="left:28.0%; margin-left:-78px">0,39</div></div></div><div class="drow" style="opacity:.45"><div class="dname">Lexikon<small>Signalwörter wie „Klimahysterie“ oder „mehr Klimaschutz“</small></div><div class="dtrack"><div class="dci" style="left:16.0%;width:19.0%"></div><div class="ddot" style="left:25.5%"></div><div class="dval" style="left:16.0%; margin-left:-78px">0,26</div></div></div><div class="dtrack" style="top:0; height:328px; position:absolute"><div class="dline" style="left:60%; top:0; bottom:0"><span>Kriterium 0,6</span></div></div></div>
<div class="daxis" style="border-top:1px solid #bdbdbd; padding-top:4px"><span style="left:0%">0</span><span style="left:25%">0,25</span><span style="left:50%">0,5</span><span style="left:75%">0,75</span><span style="left:100%">1</span></div>
<div class="atitle" style="left:354px; right:154px; top:618px; text-align:center">Makro-F1: Mittel der F1-Werte für pro, neutral und contra (0 = nichts erkannt, 1 = alles richtig)</div>
<div class="credit" style="left:64px">Makro-F1 auf 100 Test-Ausschnitten, gewichtet nach Ziehungswahrscheinlichkeit, Balken: 95-%-Bootstrap-Intervall</div>

---

<!-- _class: c3 -->

<div class="bar" style="--p:56.5%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:96px">
<h1>Häufigster Fehler: Eine bloße Erwähnung gilt als Zustimmung</h1>
</div>
<div style="position:absolute; left:64px; top:260px; width:1060px">
<div class="quote" style="font-size:38px">„Die Zeitungen sind doch jeden Tag voll davon: <mark>Klimawandel</mark>, alternde Gesellschaft, anwachsende Verkehrslawinen, Krankheiten wie Alzheimer oder Krebs.“</div>
<div class="src">GRÜNE, 2004</div>
<div style="margin-top:34px"><span class="tag" style="background:#8a8a8a">Wir: neutral</span><span class="tag" style="background:#2166ac">Modell: pro</span></div>
</div>
<div class="stat" style="position:absolute; left:64px; top:560px"><b style="font-size:48px">13 von 23</b><span>neutralen Test-Ausschnitten hat das Modell als pro gelesen</span></div>

---

<!-- _class: c4 -->

<div class="bar" style="--p:60.9%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:92px">
<h1>H1: Die Google-Suchen wirken nur mit geglättetem April 2022</h1>
</div>
<div style="position:absolute; left:64px; top:250px; width:400px">
<img src="img/fd/fig_trends_spike.svg" style="width:400px">
<div class="cap" style="font-size:16px">Google-Suchen „Klimawandel“ je Monat</div>
<div class="stat" style="margin-top:28px"><b style="font-size:48px">5 von 12</b><span>Robustheitsprüfungen stützen H1,<br>die Regel verlangt alle</span></div>
</div>
<div class="fx" style="left:500px; top:262px; width:716px"><div class="fxrow"><div class="fxname">Google-Suchen<small>alle Monate</small></div><div class="fxtrack"><div class="fxci" style="left:12.7%;width:calc(65.3% - 12.7%);background:#d99a00;opacity:.35"></div><div class="fxdot" style="left:38.9%;background:#d99a00"></div><div class="fxval" style="left:calc(65.3% + 14px)">0,44 <span style="font-weight:400;color:#8a8a8a;font-size:16px">[−0,06;&nbsp;0,94]</span></div></div></div><div class="fxrow"><div class="fxname">Google-Suchen<small>April 2022 geglättet</small></div><div class="fxtrack"><div class="fxci" style="left:35.8%;width:calc(44.7% - 35.8%);background:#d99a00;opacity:.35"></div><div class="fxdot" style="left:40.5%;background:#d99a00"></div><div class="fxval" style="left:calc(44.7% + 14px)">0,46 <span style="font-weight:400;color:#8a8a8a;font-size:16px">[0,38;&nbsp;0,55]</span></div></div></div><div class="fxrow"><div class="fxname">Temperatur weltweit<small></small></div><div class="fxtrack"><div class="fxci" style="left:4.2%;width:calc(22.1% - 4.2%);background:#d7301f;opacity:.35"></div><div class="fxdot" style="left:12.7%;background:#d7301f"></div><div class="fxval" style="left:calc(22.1% + 14px)">−0,05 <span style="font-weight:400;color:#8a8a8a;font-size:16px">[−0,22;&nbsp;0,11]</span></div></div></div><div class="fxrow"><div class="fxname">Katastrophen weltweit<small></small></div><div class="fxtrack"><div class="fxci" style="left:6.8%;width:calc(27.4% - 6.8%);background:#1b9e77;opacity:.35"></div><div class="fxdot" style="left:17.4%;background:#1b9e77"></div><div class="fxval" style="left:calc(27.4% + 14px)">0,03 <span style="font-weight:400;color:#8a8a8a;font-size:16px">[−0,17;&nbsp;0,22]</span></div></div></div><div class="fxtrack" style="position:absolute;top:0;height:264px"><div class="zero" style="left:15.8%"></div></div><div class="xaxis" style="left:270px; right:0; top:274px"><span style="left:2.7%">−0,25</span><span style="left:15.9%">0</span><span style="left:29.0%">0,25</span><span style="left:42.2%">0,5</span><span style="left:55.3%">0,75</span><span style="left:68.5%">1</span></div><div class="atitle" style="left:270px; right:0; top:302px; text-align:center">standardisierter Effekt auf den Klima-Anteil (0 = kein Effekt)</div></div>
<div class="credit" style="left:64px">Standardisierte Effekte auf den Klima-Anteil, Summe der Verzögerungen 0–3 Monate, trend- und saisonbereinigt, 95-%-Intervall (Newey-West)</div>

---

<!-- _class: c4 -->
<!-- _paginate: hold -->

<div class="bar" style="--p:60.9%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:92px">
<h1>H1: Die Google-Suchen wirken nur mit geglättetem April 2022</h1>
</div>
<div style="position:absolute; left:64px; top:250px; width:400px">
<img src="img/fd/fig_trends_spike.svg" style="width:400px">
<div class="cap" style="font-size:16px">Google-Suchen „Klimawandel“ je Monat</div>
<div class="stat" style="margin-top:28px"><b style="font-size:48px">5 von 12</b><span>Robustheitsprüfungen stützen H1,<br>die Regel verlangt alle</span></div>
</div>
<div class="fx" style="left:500px; top:262px; width:716px"><div class="fxrow"><div class="fxname">Google-Suchen<small>alle Monate</small></div><div class="fxtrack"><div class="fxci" style="left:12.7%;width:calc(65.3% - 12.7%);background:#d99a00;opacity:.35"></div><div class="fxdot" style="left:38.9%;background:#d99a00"></div><div class="fxval" style="left:calc(65.3% + 14px)">0,44 <span style="font-weight:400;color:#8a8a8a;font-size:16px">[−0,06;&nbsp;0,94]</span></div></div></div><div class="fxrow"><div class="fxname">Google-Suchen<small>April 2022 geglättet</small></div><div class="fxtrack"><div class="fxci" style="left:35.8%;width:calc(44.7% - 35.8%);background:#d99a00;opacity:.35"></div><div class="fxdot" style="left:40.5%;background:#d99a00"></div><div class="fxval" style="left:calc(44.7% + 14px)">0,46 <span style="font-weight:400;color:#8a8a8a;font-size:16px">[0,38;&nbsp;0,55]</span></div></div></div><div class="fxrow"><div class="fxname">Temperatur weltweit<small></small></div><div class="fxtrack"><div class="fxci" style="left:4.2%;width:calc(22.1% - 4.2%);background:#d7301f;opacity:.35"></div><div class="fxdot" style="left:12.7%;background:#d7301f"></div><div class="fxval" style="left:calc(22.1% + 14px)">−0,05 <span style="font-weight:400;color:#8a8a8a;font-size:16px">[−0,22;&nbsp;0,11]</span></div></div></div><div class="fxrow"><div class="fxname">Katastrophen weltweit<small></small></div><div class="fxtrack"><div class="fxci" style="left:6.8%;width:calc(27.4% - 6.8%);background:#1b9e77;opacity:.35"></div><div class="fxdot" style="left:17.4%;background:#1b9e77"></div><div class="fxval" style="left:calc(27.4% + 14px)">0,03 <span style="font-weight:400;color:#8a8a8a;font-size:16px">[−0,17;&nbsp;0,22]</span></div></div></div><div class="fxtrack" style="position:absolute;top:0;height:264px"><div class="zero" style="left:15.8%"></div></div><div class="xaxis" style="left:270px; right:0; top:274px"><span style="left:2.7%">−0,25</span><span style="left:15.9%">0</span><span style="left:29.0%">0,25</span><span style="left:42.2%">0,5</span><span style="left:55.3%">0,75</span><span style="left:68.5%">1</span></div><div class="atitle" style="left:270px; right:0; top:302px; text-align:center">standardisierter Effekt auf den Klima-Anteil (0 = kein Effekt)</div></div>
<div class="credit" style="left:64px">Standardisierte Effekte auf den Klima-Anteil, Summe der Verzögerungen 0–3 Monate, trend- und saisonbereinigt, 95-%-Intervall (Newey-West)</div>

<div style="position:absolute; inset:0; background:rgba(17,17,17,.6)"></div>
<div style="position:absolute; left:48px; top:72px; width:1184px; height:600px; background:#fff; border-radius:10px; box-shadow:0 12px 40px rgba(0,0,0,.35)">
<div style="position:absolute; left:48px; top:36px; width:1088px">
<div class="kicker">Mögliche Erklärung für den April 2022</div>
<h1 style="margin-top:8px; font-size:34px">Am 22. April 2022 zeigte die Google-Startseite den Klimawandel im Zeitraffer</h1>
</div>
<img src="img/photos/doodle_earth_day_2022.png" style="position:absolute; left:48px; top:176px; width:1088px">
<div style="position:absolute; left:48px; top:428px; width:1088px; font-size:20px; line-height:1.4; color:#5c5c5c">Kilimandscharo 1986 und 2020. Das Doodle zum Earth Day zeigte außerdem Gletscher in Grönland, die Korallenbleiche am Great Barrier Reef und das Waldsterben im Harz. Die Suchspitze „Klimawandel“ liegt in derselben Woche, 17. bis 24. April 2022.</div>
<div style="position:absolute; left:48px; bottom:20px; font-size:11px; color:#8a8a8a">Bild: Google Doodle „Earth Day 2022“ (doodles.google), Google Earth Timelapse. Ob ein Klick auf das Doodle zur Suche „Klimawandel“ führte, haben wir nicht geprüft.</div>
</div>

---

<!-- _class: c4 -->
<!-- _paginate: hold -->

<div class="bar" style="--p:60.9%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:92px">
<h1>H1: Die Google-Suchen wirken nur mit geglättetem April 2022</h1>
</div>
<div style="position:absolute; left:64px; top:250px; width:400px">
<img src="img/fd/fig_trends_spike.svg" style="width:400px">
<div class="cap" style="font-size:16px">Google-Suchen „Klimawandel“ je Monat</div>
<div class="stat" style="margin-top:28px"><b style="font-size:48px">5 von 12</b><span>Robustheitsprüfungen stützen H1,<br>die Regel verlangt alle</span></div>
</div>
<div class="fx" style="left:500px; top:262px; width:716px"><div class="fxrow"><div class="fxname">Google-Suchen<small>alle Monate</small></div><div class="fxtrack"><div class="fxci" style="left:12.7%;width:calc(65.3% - 12.7%);background:#d99a00;opacity:.35"></div><div class="fxdot" style="left:38.9%;background:#d99a00"></div><div class="fxval" style="left:calc(65.3% + 14px)">0,44 <span style="font-weight:400;color:#8a8a8a;font-size:16px">[−0,06;&nbsp;0,94]</span></div></div></div><div class="fxrow"><div class="fxname">Google-Suchen<small>April 2022 geglättet</small></div><div class="fxtrack"><div class="fxci" style="left:35.8%;width:calc(44.7% - 35.8%);background:#d99a00;opacity:.35"></div><div class="fxdot" style="left:40.5%;background:#d99a00"></div><div class="fxval" style="left:calc(44.7% + 14px)">0,46 <span style="font-weight:400;color:#8a8a8a;font-size:16px">[0,38;&nbsp;0,55]</span></div></div></div><div class="fxrow"><div class="fxname">Temperatur weltweit<small></small></div><div class="fxtrack"><div class="fxci" style="left:4.2%;width:calc(22.1% - 4.2%);background:#d7301f;opacity:.35"></div><div class="fxdot" style="left:12.7%;background:#d7301f"></div><div class="fxval" style="left:calc(22.1% + 14px)">−0,05 <span style="font-weight:400;color:#8a8a8a;font-size:16px">[−0,22;&nbsp;0,11]</span></div></div></div><div class="fxrow"><div class="fxname">Katastrophen weltweit<small></small></div><div class="fxtrack"><div class="fxci" style="left:6.8%;width:calc(27.4% - 6.8%);background:#1b9e77;opacity:.35"></div><div class="fxdot" style="left:17.4%;background:#1b9e77"></div><div class="fxval" style="left:calc(27.4% + 14px)">0,03 <span style="font-weight:400;color:#8a8a8a;font-size:16px">[−0,17;&nbsp;0,22]</span></div></div></div><div class="fxtrack" style="position:absolute;top:0;height:264px"><div class="zero" style="left:15.8%"></div></div><div class="xaxis" style="left:270px; right:0; top:274px"><span style="left:2.7%">−0,25</span><span style="left:15.9%">0</span><span style="left:29.0%">0,25</span><span style="left:42.2%">0,5</span><span style="left:55.3%">0,75</span><span style="left:68.5%">1</span></div><div class="atitle" style="left:270px; right:0; top:302px; text-align:center">standardisierter Effekt auf den Klima-Anteil (0 = kein Effekt)</div></div>
<div class="credit" style="left:64px">Standardisierte Effekte auf den Klima-Anteil, Summe der Verzögerungen 0–3 Monate, trend- und saisonbereinigt, 95-%-Intervall (Newey-West)</div>

---

<!-- _class: c4 -->

<div class="bar" style="--p:65.2%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="bg" style="background-image:url(img/photos/sitze_neitzel.jpg); background-position:50% 50%"></div>
<div class="t" style="top:92px; width:760px">
<h1>Nach 23 von 30 Hitzewellen sprach der Bundestag mehr über Klima</h1>
</div>
<div style="position:absolute; left:64px; top:290px; width:700px">
<div class="src" style="margin:0 0 14px; color:#111; font-weight:600">Bundestag, 25. Juni 2026, in der Hitzewoche</div>
<div class="voice" style="position:relative; left:0; width:700px; grid-template-columns:110px 1fr"><div class="lab" style="border-color:#111; color:#111">CDU/CSU</div><div class="s" style="font-size:24px">„Denn unabhängig davon, welche Meinung man zum Klimawandel hat: Die Hitze ist da, die Gesundheitsfolgen sind da, und die Verantwortung ist auch da.“</div></div>
<div class="voice" style="position:relative; left:0; width:700px; margin-top:26px; grid-template-columns:110px 1fr"><div class="lab" style="border-color:#009ee0; color:#009ee0">AfD</div><div class="s" style="font-size:24px">„Auch wenn das Wetter aktuell gerade heiß ist, steht das Klima nicht vor den katastrophalen Entwicklungen, die Sie in Horrorszenarien immer an die Wand malen.“</div></div>
</div>
<div class="credit" style="left:64px">Hitzewellen nach RKI; je zwei Sitzungswochen vorher und nachher, beschreibend, ohne Test. Oft liegt die Sommerpause dazwischen. Foto: Plenarsaal, 30. September 2019. Ole Neitzel, CC BY-SA 4.0</div>

---
<!-- _class: c4 -->

<div class="bar" style="--p:69.6%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:92px">
<h1>2026: siebenmal so viele Hitzetote wie 2025, aber weniger Klima im Bundestag</h1>
</div>
<div style="position:absolute; left:64px; top:262px; width:118px; font-size:17px; line-height:1.35">
<div style="height:232px; color:#a50f15; font-weight:600">geschätzte Hitzetote pro Jahr</div>
<div style="color:#5b4bc4; font-weight:600">Klima-Anteil im Bundestag, in % aller Sätze</div>
</div>
<div class="gl" style="left:250px; right:64px; top:306px"></div><div class="yl" style="left:182px; width:60px; top:296px">15.000</div>
<div class="gl" style="left:250px; right:64px; top:369px"></div><div class="yl" style="left:182px; width:60px; top:359px">10.000</div>
<div class="gl" style="left:250px; right:64px; top:431px"></div><div class="yl" style="left:182px; width:60px; top:421px">5.000</div>
<div class="yl" style="left:182px; width:60px; top:484px">0</div>
<div class="gl" style="left:250px; right:64px; top:544px"></div><div class="yl" style="left:182px; width:60px; top:534px">1&nbsp;%</div>
<div class="gl" style="left:250px; right:64px; top:592px"></div><div class="yl" style="left:182px; width:60px; top:582px">2&nbsp;%</div>
<div class="yl" style="left:182px; width:60px; top:648px">Jahr</div>
<div style="position:absolute; left:250px; right:64px; top:262px; display:flex; gap:6px"><div style="flex:1 1 0; min-width:0; display:flex; flex-direction:column; align-items:center"><div style="height:232px; width:100%; display:flex; flex-direction:column; justify-content:flex-end; align-items:center"><span style="font-size:15px; color:#8a8a8a">1.314</span><div style="width:64%; height:16px; background:#fc9272"></div></div><div style="height:150px; width:100%; display:flex; flex-direction:column; justify-content:flex-start; align-items:center; border-top:2px solid #111"><div style="width:64%; height:38px; background:#5b4bc4; opacity:0.45"></div><span style="font-size:15px; color:#8a8a8a">0,8&nbsp;%</span></div><span style="font-size:15px; color:#5c5c5c; margin-top:4px">2016</span></div><div style="flex:1 1 0; min-width:0; display:flex; flex-direction:column; align-items:center"><div style="height:232px; width:100%; display:flex; flex-direction:column; justify-content:flex-end; align-items:center"><span style="font-size:15px; color:#8a8a8a">1.262</span><div style="width:64%; height:16px; background:#fc9272"></div></div><div style="height:150px; width:100%; display:flex; flex-direction:column; justify-content:flex-start; align-items:center; border-top:2px solid #111"><div style="width:64%; height:29px; background:#5b4bc4; opacity:0.45"></div><span style="font-size:15px; color:#8a8a8a">0,61&nbsp;%</span></div><span style="font-size:15px; color:#5c5c5c; margin-top:4px">2017</span></div><div style="flex:1 1 0; min-width:0; display:flex; flex-direction:column; align-items:center"><div style="height:232px; width:100%; display:flex; flex-direction:column; justify-content:flex-end; align-items:center"><span style="font-size:15px; color:#8a8a8a">9.127</span><div style="width:64%; height:114px; background:#fc9272"></div></div><div style="height:150px; width:100%; display:flex; flex-direction:column; justify-content:flex-start; align-items:center; border-top:2px solid #111"><div style="width:64%; height:61px; background:#5b4bc4; opacity:0.45"></div><span style="font-size:15px; color:#8a8a8a">1,28&nbsp;%</span></div><span style="font-size:15px; color:#5c5c5c; margin-top:4px">2018</span></div><div style="flex:1 1 0; min-width:0; display:flex; flex-direction:column; align-items:center"><div style="height:232px; width:100%; display:flex; flex-direction:column; justify-content:flex-end; align-items:center"><span style="font-size:15px; color:#8a8a8a">7.387</span><div style="width:64%; height:93px; background:#fc9272"></div></div><div style="height:150px; width:100%; display:flex; flex-direction:column; justify-content:flex-start; align-items:center; border-top:2px solid #111"><div style="width:64%; height:104px; background:#5b4bc4; opacity:0.45"></div><span style="font-size:15px; color:#8a8a8a">2,17&nbsp;%</span></div><span style="font-size:15px; color:#5c5c5c; margin-top:4px">2019</span></div><div style="flex:1 1 0; min-width:0; display:flex; flex-direction:column; align-items:center"><div style="height:232px; width:100%; display:flex; flex-direction:column; justify-content:flex-end; align-items:center"><span style="font-size:15px; color:#8a8a8a">3.481</span><div style="width:64%; height:44px; background:#fc9272"></div></div><div style="height:150px; width:100%; display:flex; flex-direction:column; justify-content:flex-start; align-items:center; border-top:2px solid #111"><div style="width:64%; height:70px; background:#5b4bc4; opacity:0.45"></div><span style="font-size:15px; color:#8a8a8a">1,46&nbsp;%</span></div><span style="font-size:15px; color:#5c5c5c; margin-top:4px">2020</span></div><div style="flex:1 1 0; min-width:0; display:flex; flex-direction:column; align-items:center"><div style="height:232px; width:100%; display:flex; flex-direction:column; justify-content:flex-end; align-items:center"><span style="font-size:15px; color:#8a8a8a">1.577</span><div style="width:64%; height:20px; background:#fc9272"></div></div><div style="height:150px; width:100%; display:flex; flex-direction:column; justify-content:flex-start; align-items:center; border-top:2px solid #111"><div style="width:64%; height:82px; background:#5b4bc4; opacity:0.45"></div><span style="font-size:15px; color:#8a8a8a">1,71&nbsp;%</span></div><span style="font-size:15px; color:#5c5c5c; margin-top:4px">2021</span></div><div style="flex:1 1 0; min-width:0; display:flex; flex-direction:column; align-items:center"><div style="height:232px; width:100%; display:flex; flex-direction:column; justify-content:flex-end; align-items:center"><span style="font-size:15px; color:#8a8a8a">4.050</span><div style="width:64%; height:51px; background:#fc9272"></div></div><div style="height:150px; width:100%; display:flex; flex-direction:column; justify-content:flex-start; align-items:center; border-top:2px solid #111"><div style="width:64%; height:86px; background:#5b4bc4; opacity:0.45"></div><span style="font-size:15px; color:#8a8a8a">1,8&nbsp;%</span></div><span style="font-size:15px; color:#5c5c5c; margin-top:4px">2022</span></div><div style="flex:1 1 0; min-width:0; display:flex; flex-direction:column; align-items:center"><div style="height:232px; width:100%; display:flex; flex-direction:column; justify-content:flex-end; align-items:center"><span style="font-size:15px; color:#8a8a8a">2.562</span><div style="width:64%; height:32px; background:#fc9272"></div></div><div style="height:150px; width:100%; display:flex; flex-direction:column; justify-content:flex-start; align-items:center; border-top:2px solid #111"><div style="width:64%; height:97px; background:#5b4bc4; opacity:0.45"></div><span style="font-size:15px; color:#8a8a8a">2,01&nbsp;%</span></div><span style="font-size:15px; color:#5c5c5c; margin-top:4px">2023</span></div><div style="flex:1 1 0; min-width:0; display:flex; flex-direction:column; align-items:center"><div style="height:232px; width:100%; display:flex; flex-direction:column; justify-content:flex-end; align-items:center"><span style="font-size:15px; color:#8a8a8a">2.162</span><div style="width:64%; height:27px; background:#fc9272"></div></div><div style="height:150px; width:100%; display:flex; flex-direction:column; justify-content:flex-start; align-items:center; border-top:2px solid #111"><div style="width:64%; height:68px; background:#5b4bc4; opacity:0.45"></div><span style="font-size:15px; color:#8a8a8a">1,41&nbsp;%</span></div><span style="font-size:15px; color:#5c5c5c; margin-top:4px">2024</span></div><div style="flex:1 1 0; min-width:0; display:flex; flex-direction:column; align-items:center"><div style="height:232px; width:100%; display:flex; flex-direction:column; justify-content:flex-end; align-items:center"><span style="font-size:15px; color:#8a8a8a">2.151</span><div style="width:64%; height:27px; background:#fc9272"></div></div><div style="height:150px; width:100%; display:flex; flex-direction:column; justify-content:flex-start; align-items:center; border-top:2px solid #111"><div style="width:64%; height:110px; background:#5b4bc4; opacity:1"></div><span style="font-size:15px; font-weight:600; color:#111">2,29&nbsp;%</span></div><span style="font-size:15px; color:#5c5c5c; margin-top:4px">2025</span></div><div style="flex:1 1 0; min-width:0; display:flex; flex-direction:column; align-items:center"><div style="height:232px; width:100%; display:flex; flex-direction:column; justify-content:flex-end; align-items:center"><span style="font-size:15px; font-weight:600; color:#111">15.955</span><div style="width:64%; height:200px; background:#a50f15"></div></div><div style="height:150px; width:100%; display:flex; flex-direction:column; justify-content:flex-start; align-items:center; border-top:2px solid #111"><div style="width:64%; height:88px; background:#5b4bc4; opacity:1"></div><span style="font-size:15px; font-weight:600; color:#111">1,84&nbsp;%</span></div><span style="font-size:15px; color:#5c5c5c; margin-top:4px">2026</span></div></div>
<div class="credit" style="left:64px">Hitzetote: Schätzung des RKI, Summe je Jahr. 2026: Januar bis September. Beschreibend, ohne Test</div>

---

<!-- _class: c4 -->

<div class="bar" style="--p:73.9%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="col" style="left:0; right:auto; width:400px; background-image:url(img/photos/camping_brasilia_2026.jpg); background-position:50% 50%"></div>
<div class="t" style="left:460px; top:92px; width:756px">
<h1>H2: Deutsche Temperatur wirkt stärker als weltweite, aber nur mit April 2022</h1>
</div>
<div style="position:absolute; left:730px; top:240px; display:flex; gap:24px; font-size:16px; color:#5c5c5c"><span style="display:flex; align-items:center; gap:8px"><span style="display:inline-block; width:16px; height:16px; border-radius:50%; background:#5c5c5c"></span>Hauptmodell</span><span style="display:flex; align-items:center; gap:8px"><span style="display:inline-block; width:12px; height:12px; border-radius:50%; border:2px solid #8a8a8a"></span>April 2022 geglättet</span></div>
<div class="fx" style="left:460px; top:268px; width:756px"><div class="fxrow"><div class="fxname">Temperatur<small>Deutschland</small></div><div class="fxtrack" style="right:110px"><div class="fxci" style="top:22px;left:41.0%;width:49.0%;background:#8f1d12;opacity:.35"></div><div class="fxdot" style="top:14px;left:65.0%;background:#8f1d12"></div><div class="fxci" style="top:47px;height:4px;left:28.0%;width:42.0%;background:#8f1d12;opacity:.18"></div><div class="fxdot" style="top:42px;width:14px;height:14px;margin-left:-7px;box-sizing:border-box;left:49.0%;background:#fff;border:2px solid #8f1d12"></div></div><div style="position:absolute; right:0; top:8px; width:100px; text-align:right; line-height:1.3"><b style="font-size:20px">0,25</b><br><span style="font-size:16px; color:#8a8a8a">0,09</span></div></div><div class="fxrow"><div class="fxname">Temperatur<small>weltweit</small></div><div class="fxtrack" style="right:110px"><div class="fxci" style="top:22px;left:13.0%;width:29.0%;background:#d7301f;opacity:.35"></div><div class="fxdot" style="top:14px;left:28.0%;background:#d7301f"></div><div class="fxci" style="top:47px;height:4px;left:12.0%;width:27.0%;background:#d7301f;opacity:.18"></div><div class="fxdot" style="top:42px;width:14px;height:14px;margin-left:-7px;box-sizing:border-box;left:26.0%;background:#fff;border:2px solid #d7301f"></div></div><div style="position:absolute; right:0; top:8px; width:100px; text-align:right; line-height:1.3"><b style="font-size:20px">−0,12</b><br><span style="font-size:16px; color:#8a8a8a">−0,14</span></div></div><div class="fxrow"><div class="fxname">Katastrophen<small>Deutschland</small></div><div class="fxtrack" style="right:110px"><div class="fxci" style="top:22px;left:24.0%;width:46.0%;background:#1b9e77;opacity:.35"></div><div class="fxdot" style="top:14px;left:47.0%;background:#1b9e77"></div><div class="fxci" style="top:47px;height:4px;left:31.0%;width:44.0%;background:#1b9e77;opacity:.18"></div><div class="fxdot" style="top:42px;width:14px;height:14px;margin-left:-7px;box-sizing:border-box;left:53.0%;background:#fff;border:2px solid #1b9e77"></div></div><div style="position:absolute; right:0; top:8px; width:100px; text-align:right; line-height:1.3"><b style="font-size:20px">0,07</b><br><span style="font-size:16px; color:#8a8a8a">0,13</span></div></div><div class="fxrow"><div class="fxname">Katastrophen<small>restliche Welt</small></div><div class="fxtrack" style="right:110px"><div class="fxci" style="top:22px;left:29.0%;width:38.0%;background:#1b9e77;opacity:.35"></div><div class="fxdot" style="top:14px;left:48.0%;background:#1b9e77"></div><div class="fxci" style="top:47px;height:4px;left:30.0%;width:35.0%;background:#1b9e77;opacity:.18"></div><div class="fxdot" style="top:42px;width:14px;height:14px;margin-left:-7px;box-sizing:border-box;left:48.0%;background:#fff;border:2px solid #1b9e77"></div></div><div style="position:absolute; right:0; top:8px; width:100px; text-align:right; line-height:1.3"><b style="font-size:20px">0,08</b><br><span style="font-size:16px; color:#8a8a8a">0,08</span></div></div><div class="fxtrack" style="position:absolute;top:0;height:264px;right:110px"><div class="zero" style="left:40%"></div></div><div class="xaxis" style="left:270px; right:110px; top:274px"><span style="left:15%">−0,25</span><span style="left:40%">0</span><span style="left:65%">0,25</span><span style="left:90%">0,5</span></div><div class="atitle" style="left:270px; right:110px; top:302px; text-align:center">standardisierter Effekt auf den Klima-Anteil (0 = kein Effekt)</div></div>
<div style="position:absolute; left:460px; top:604px; font-size:19px; color:#5c5c5c"><b style="font-size:40px; font-weight:600; letter-spacing:-1px; color:#111">6 von 12</b>&nbsp; Robustheitsprüfungen stützen H2</div>
<div class="credit" style="left:460px">Standardisierte Effekte auf den Klima-Anteil, Summe der Verzögerungen 0–3 Monate, 95-%-Intervall. Foto: Campingplatz Le Brasilia, Canet-en-Roussillon, Frankreich, nach dem Waldbrand vom 2. Juli 2026. Aurelio Cárdenas, CC BY 4.0</div>

---

<!-- _class: c4 -->

<div class="bar" style="--p:78.3%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:92px">
<h1>Fünf Fraktionen zu 80&nbsp;% pro Klimaschutz, die AfD spricht von Klimareligion</h1>
</div>
<div style="position:absolute; left:64px; top:250px; width:540px; border-top:8px solid #46962b; padding-top:22px">
<div class="quote" style="font-size:36px">„Die Klimakrise wird mehr und mehr zur Überlebensfrage dieses Jahrhunderts.“</div>
<div class="src">GRÜNE, 6. September 2023</div>
</div>
<div style="position:absolute; left:676px; top:250px; width:540px; border-top:8px solid #009ee0; padding-top:22px">
<div class="quote" style="font-size:36px">„Und im deutschen Interesse wäre es, endlich dieser Klimareligion abzuschwören und die falschen Propheten in die Wüste zu schicken.“</div>
<div class="src">AfD, 20. Oktober 2022</div>
</div>
<div style="position:absolute; left:676px; top:590px; width:540px; font-size:19px; color:#5c5c5c">Weitere Wörter aus AfD-Reden: <span class="nw">Klimahysterie, Klimasekte,</span> <span class="nw">Klimawahn, Klimaideologie</span></div>

---

<!-- _class: c4 -->

<div class="bar" style="--p:82.6%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:92px">
<h1>H3: Die Haltung trennt die Parteien, Regierung und Opposition kaum</h1>
</div>
<div style="position:absolute; left:64px; top:250px; width:440px">
<div style="border-top:4px solid #111; padding-top:10px"><div style="font-size:25px; font-weight:600">Parteien: <span style="color:#5b4bc4">deutlich</span></div><div style="font-size:19px; color:#5c5c5c; line-height:1.45; margin-top:6px">AfD 75&nbsp;% contra, alle anderen höchstens 5&nbsp;%</div></div>
<div style="border-top:4px solid #111; padding-top:10px; margin-top:36px"><div style="font-size:25px; font-weight:600">Regierung vs. Opposition: <span style="color:#8a8a8a">kaum</span></div><div style="font-size:19px; color:#5c5c5c; line-height:1.45; margin-top:6px">Opposition 18&nbsp;% contra, Regierung 3&nbsp;%, fast nur wegen der AfD.<br>Innerhalb einer Partei: CDU/CSU 4 → 10&nbsp;%,<br>SPD und GRÜNE unverändert.</div></div>
</div>
<div style="position:absolute; left:560px; top:248px; width:656px"><div class="sb"><span>GRÜNE</span><div class="track"><div style="width:91.9%;background:#2166ac"></div><div style="width:7.0%;background:#d9d9d9"></div><div style="width:1.1%;background:#b2182b"></div></div><span class="num" style="color:#111">1,1&nbsp;%</span></div><div class="sb"><span>SPD</span><div class="track"><div style="width:86.8%;background:#2166ac"></div><div style="width:11.3%;background:#d9d9d9"></div><div style="width:1.9%;background:#b2182b"></div></div><span class="num" style="color:#111">1,9&nbsp;%</span></div><div class="sb"><span>DIE LINKE</span><div class="track"><div style="width:85.8%;background:#2166ac"></div><div style="width:11.3%;background:#d9d9d9"></div><div style="width:2.9%;background:#b2182b"></div></div><span class="num" style="color:#111">2,9&nbsp;%</span></div><div class="sb"><span>CDU/CSU</span><div class="track"><div style="width:80.1%;background:#2166ac"></div><div style="width:14.5%;background:#d9d9d9"></div><div style="width:5.4%;background:#b2182b"></div></div><span class="num" style="color:#111">5,4&nbsp;%</span></div><div class="sb"><span>FDP</span><div class="track"><div style="width:80.0%;background:#2166ac"></div><div style="width:14.5%;background:#d9d9d9"></div><div style="width:5.4%;background:#b2182b"></div></div><span class="num" style="color:#111">5,4&nbsp;%</span></div><div class="sb"><span>AfD</span><div class="track"><div style="width:12.6%;background:#2166ac"></div><div style="width:12.1%;background:#d9d9d9"></div><div style="width:75.4%;background:#b2182b"></div></div><span class="num" style="color:#b2182b">75,4&nbsp;%</span></div>
<div class="xaxis" style="position:relative; margin:6px 0 0 136px; width:432px"><span style="left:0%">0</span><span style="left:25%">25</span><span style="left:50%">50</span><span style="left:75%">75</span><span style="left:100%">100&nbsp;%</span></div>
<div style="margin:8px 0 0 136px; width:432px; text-align:center; font-size:15px; color:#5c5c5c">Anteil an den Ausschnitten der Fraktion</div>
<div style="font-size:15px; color:#8a8a8a; margin-top:10px"><span style="color:#2166ac; font-weight:600">pro</span>&nbsp;&nbsp;<span style="color:#8a8a8a; font-weight:600">neutral</span>&nbsp;&nbsp;<span style="color:#b2182b; font-weight:600">contra</span>, Zahl: Anteil contra</div>
</div>
<div class="credit" style="left:64px">Anteil contra an den Ausschnitten, Labels des Sprachmodells, 42.080 Ausschnitte 2004–2026. Cramérs V: Parteien 0,50 (p &lt; 0,001), Regierung/Opposition 0,25, innerhalb der Partei 0,05 (p = 0,02); Permutationstest über ganze Reden</div>

---
<!-- _class: c4 -->

<div class="bar" style="--p:87.0%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:92px">
<h1>H1b: Mit der AfD 2017 sank der Pro-Anteil von 85 auf 75&nbsp;%</h1>
</div>
<img src="img/fd/fig_pro_share.svg" style="position:absolute; left:52px; top:250px; width:820px">
<div class="atitle" style="left:34px; top:430px; transform:translate(-50%, -50%) rotate(-90deg); white-space:nowrap; font-size:15px">Ausschnitte mit Haltung pro</div>
<div class="atitle" style="left:433px; top:626px; transform:translateX(-50%); font-size:15px">Jahr</div>
<div style="position:absolute; left:900px; top:270px; width:316px; font-size:20px; line-height:1.45">
<div style="font-weight:600; margin-bottom:6px">Kein Signal bewegt <span class="nw">den Pro-Anteil</span></div>
<div style="color:#5c5c5c"><span class="nw">Suchen 0,11 [−0,05; 0,27]</span><br><span class="nw">Temperatur 0,03 [−0,09; 0,16]</span><br><span class="nw">Katastrophen −0,06 [−0,23; 0,11]</span></div>
<div style="color:#5c5c5c; margin-top:18px">Innerhalb jeder Fraktion ändert sich der Pro-Anteil nach 2017 um höchstens 3 Punkte.</div>
</div>
<div style="position:absolute; left:900px; top:560px; width:316px; display:grid; grid-template-columns:1fr 1fr; row-gap:6px; font-size:16px; color:#5c5c5c"><span style="grid-column:1 / 3; display:flex; align-items:center; gap:8px; color:#5b4bc4; font-weight:600"><span style="display:inline-block; width:22px; height:5px; background:#5b4bc4"></span>alle Fraktionen</span><span style="display:flex; align-items:center; gap:8px"><span style="display:inline-block; width:22px; height:3px; background:#111111; opacity:0.35"></span>CDU/CSU</span><span style="display:flex; align-items:center; gap:8px"><span style="display:inline-block; width:22px; height:3px; background:#e3000f; opacity:0.35"></span>SPD</span><span style="display:flex; align-items:center; gap:8px"><span style="display:inline-block; width:22px; height:3px; background:#46962b; opacity:0.35"></span>GRÜNE</span><span style="display:flex; align-items:center; gap:8px"><span style="display:inline-block; width:22px; height:3px; background:#be3075; opacity:0.35"></span>DIE LINKE</span><span style="display:flex; align-items:center; gap:8px"><span style="display:inline-block; width:22px; height:3px; background:#d4b000; opacity:0.35"></span>FDP</span><span style="display:flex; align-items:center; gap:8px"><span style="display:inline-block; width:22px; height:3px; background:#009ee0"></span>AfD</span></div>
<div class="credit" style="left:64px">Lila: alle Fraktionen, gleitendes 12-Monats-Mittel; farbig: Fraktionen je Quartal (mind. 10 Ausschnitte). Labels des Sprachmodells, explorativ</div>

---

<!-- _class: c5 -->

<div class="bar" style="--p:91.3%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:92px">
<h1>Die Partei bestimmt, wie über Klima gesprochen wird. Wann, erklärt kein Signal verlässlich</h1>
</div>
<div style="position:absolute; left:64px; top:262px; width:1152px">
<div class="vd"><b>H1</b><span>nicht gestützt</span><span style="color:#5c5c5c">Suchen wirken nur ohne den Ausreißer April 2022, 5 von 12 Prüfungen</span></div>
<div class="vd"><b>H1b</b><span>explorativ</span><span style="color:#5c5c5c">der Pro-Anteil folgt keinem Signal, er sank mit dem Einzug der AfD</span></div>
<div class="vd"><b>H2</b><span>nicht gestützt</span><span style="color:#5c5c5c">deutsche Temperatur nur im Hauptmodell stärker, 6 von 12 Prüfungen</span></div>
<div class="vd" style="border-bottom:1px solid #e6e6e6"><b>H3</b><span style="color:#5b4bc4; font-weight:600">gestützt</span><span style="color:#5c5c5c"><span class="nw">Partei trennt die Haltung klar (V = 0,50),</span> <span class="nw">Regierung gegen Opposition schwächer (V = 0,25)</span></span></div>
</div>
<div class="field" style="height:130px"></div>

---
<!-- _class: c5 -->

<div class="bar" style="--p:95.7%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:92px">
<h1>Limitationen: Ein Ausreißer, grobe Monatsdaten und eine unsichere Haltung</h1>
</div>
<div style="position:absolute; left:64px; top:300px; width:1152px; display:grid; grid-template-columns:1fr 1fr 1fr; gap:48px"><div style="border-top:4px solid #8a8a8a; padding-top:16px"><div style="font-size:30px; font-weight:600">Ein Monat entscheidet</div><div style="font-size:23px; color:#5c5c5c; line-height:1.45; margin-top:10px">Der April 2022 trägt H1 allein. Google Trends ist ein relativer Index und anfällig für Ausreißer.</div></div><div style="border-top:4px solid #8a8a8a; padding-top:16px"><div style="font-size:30px; font-weight:600">Monate sind zu grob</div><div style="font-size:23px; color:#5c5c5c; line-height:1.45; margin-top:10px">Auf Hitzewellen reagiert der Bundestag in wenigen Sitzungswochen, im Monatsmittel geht das unter.</div></div><div style="border-top:4px solid #8a8a8a; padding-top:16px"><div style="font-size:30px; font-weight:600">Haltung ungenau</div><div style="font-size:23px; color:#5c5c5c; line-height:1.45; margin-top:10px">Das Sprachmodell hält Erwähnungen für Zustimmung. Das Goldset hat nur 200 Ausschnitte, wir selbst stimmen mit κ = 0,68 überein.</div></div></div>

---
<!-- _class: c5 -->

<div class="bar" style="--p:100.0%"></div>
<div class="chapters"><span>1 frage</span><span>2 daten</span><span>3 haltung messen</span><span>4 ergebnisse</span><span>5 fazit</span></div>

<div class="t wide" style="top:92px">
<h1>Ausblick: Wochen und Ereignisse statt Monate</h1>
</div>
<div style="position:absolute; left:64px; top:300px; width:1152px; display:grid; grid-template-columns:1fr 1fr 1fr; gap:48px"><div style="border-top:4px solid #5b4bc4; padding-top:16px"><div style="font-size:30px; font-weight:600">Wochendaten</div><div style="font-size:23px; color:#5c5c5c; line-height:1.45; margin-top:10px">nach Sitzungswochen, wie bei den Hitzewellen</div></div><div style="border-top:4px solid #5b4bc4; padding-top:16px"><div style="font-size:30px; font-weight:600">Ereignisdaten</div><div style="font-size:23px; color:#5c5c5c; line-height:1.45; margin-top:10px">Klimagipfel, Fluten, Gerichtsurteile</div></div><div style="border-top:4px solid #5b4bc4; padding-top:16px"><div style="font-size:30px; font-weight:600">Größeres Goldset</div><div style="font-size:23px; color:#5c5c5c; line-height:1.45; margin-top:10px">vor allem mehr contra außerhalb der AfD</div></div></div>

---

<!-- _class: title -->
<!-- _paginate: false -->

<div class="t wide" style="top:150px">
<div class="title-main" style="font-size:60px; line-height:1.1">Falls noch Fragen offen geblieben sind, stellen Sie diese gerne.</div>
</div>
<div class="field-years"><span>1927</span><span>2026</span></div>
<div class="field"></div>

---

<!-- _class: backup -->


<div class="t wide" style="top:56px">
<div class="kicker">Backup</div>
<h1 style="margin-top:10px">12 Robustheitsprüfungen: H1 hält meist nur mit geglättetem April 2022, H2 meist nur ohne</h1>
</div>
<div class="rob"><div class="r h"><span class="i">Nr.</span><span>Variante</span><span class="c">H1</span><span class="c">H2</span></div><div class="r"><span class="i">1</span><span>Hauptmodell</span><span class="n">–</span><span class="y">✓</span></div><div class="r sp"><span class="i">2</span><span>April 2022 interpoliert</span><span class="y">✓</span><span class="n">–</span></div><div class="r sp"><span class="i">3</span><span>Spitzenmonate weggelassen (Apr. 2022, Apr. 2023)</span><span class="y">✓</span><span class="n">–</span></div><div class="r"><span class="i">4</span><span>zweiter Trends-Export</span><span class="n">–</span><span class="y">✓</span></div><div class="r sp"><span class="i">5</span><span>zweiter Trends-Export, Spitze interpoliert</span><span class="y">✓</span><span class="n">–</span></div><div class="r"><span class="i">6</span><span>Trends-Thema „Klima“, mit Bruchmarker 2016</span><span class="n">–</span><span class="y">✓</span></div><div class="r"><span class="i">7</span><span>Trends-Thema „Klimaschutz“</span><span class="n">–</span><span class="y">✓</span></div><div class="r sp"><span class="i">8</span><span>Trends-Thema „Klimaschutz“, Spitze interpoliert</span><span class="y">✓</span><span class="n">–</span></div><div class="r"><span class="i">9</span><span>deutsche Temperatur (H1: statt der weltweiten, H2: allein)</span><span class="n">–</span><span class="n">–</span></div><div class="r"><span class="i">10</span><span>nur Verzögerungen 1–3 Monate, ohne Lag 0</span><span class="n">–</span><span class="y">✓</span></div><div class="r"><span class="i">11</span><span>Katastrophen: Todesopfer statt Anzahl</span><span class="y">✓</span><span class="n">–</span></div><div class="r"><span class="i">12</span><span>Katastrophen: Betroffene statt Anzahl</span><span class="n">–</span><span class="y">✓</span></div><div class="r sum"><span></span><span>gestützt</span><span class="y">5</span><span class="y">6</span></div></div>
<div style="position:absolute; left:900px; top:236px; width:316px; display:flex; align-items:center; gap:10px; font-size:17px; color:#5c5c5c"><span style="display:inline-block; flex:0 0 28px; height:18px; background:#efedfa"></span>April-Spitze geglättet oder weggelassen</div>
<div class="credit" style="left:64px">Klima-Anteil der Sätze. ✓ = Effekt signifikant und stärker als das Vergleichssignal (Wald-Test). Quelle: results/5_evaluation/tables/09_robustness.csv</div>

---

<!-- _class: backup -->

<div class="t wide" style="top:40px">
<div class="kicker">Backup</div>
<h1 style="margin-top:8px">Die 12 Robustheitsprüfungen als Effekte mit Intervall</h1>
</div>
<img src="img/09_robustness.png" style="position:absolute; left:176px; top:136px; height:552px">
<div class="credit" style="left:64px">Links H1: Effekt der Google-Suchen; rechts H2: Effekt der deutschen Temperatur. Standardisiert, 95-%-Intervall; gefüllt = Regel erfüllt, hohl = nicht erfüllt. (a) Klima-Sätze, (b) Hauptthema-Reden.</div>

---

<!-- _class: backup -->

<div class="t wide" style="top:40px">
<div class="kicker">Backup</div>
<h1 style="margin-top:8px">So entsteht der Effekt auf Folie 14 und 17</h1>
</div>
<div style="position:absolute; left:64px; top:160px; width:1152px; font-size:30px; line-height:1.9; font-family:'Cambria Math','STIX Two Math','Latin Modern Math',serif">
<div><i>y</i><sub>t</sub> = α + <span style="font-size:40px">Σ</span><sub><i>j</i></sub> <span style="font-size:40px">Σ</span><sub><i>k</i>=0…3</sub> β<sub><i>j,k</i></sub> · <i>x</i><sub><i>j</i>, <i>t</i>−<i>k</i></sub> + ε<sub>t</sub></div>
<div>Effekt<sub><i>j</i></sub> = β<sub><i>j</i>,0</sub> + β<sub><i>j</i>,1</sub> + β<sub><i>j</i>,2</sub> + β<sub><i>j</i>,3</sub></div>
</div>
<div style="position:absolute; left:64px; top:330px; width:560px; font-size:19px; line-height:1.45; color:#333">
<div style="font-weight:600; margin-bottom:6px">Die Größen</div>
<b><i>y</i><sub>t</sub></b>: Klima-Anteil der Sätze im Monat <i>t</i><br>
<b><i>x</i><sub><i>j</i></sub></b>: ein Signal (Suchen, Temperatur, Katastrophen), <i>k</i> = 0–3 Monate verzögert<br>
<b>Vorher</b> bei jeder Reihe: Trend und Kalendermonat herausgerechnet, dann standardisiert (Mittel 0, Standardabweichung 1)<br>
<b>Schätzung</b>: OLS mit Newey-West-Fehlern (6 Lags), daraus das 95-%-Intervall
</div>
<div style="position:absolute; left:676px; top:330px; width:540px; font-size:19px; line-height:1.45; color:#333">
<div style="font-weight:600; margin-bottom:6px">Lesart</div>
Effekt 0,25: Liegt ein Signal vier Monate lang eine Standardabweichung über seinem Normalwert, liegt der Klima-Anteil um 0,25 Standardabweichungen höher. 0 = kein Effekt.
<div style="font-weight:600; margin:16px 0 6px">Zwei Modelle</div>
<b>H1</b> (Folie 14): Suchen, Temperatur weltweit, Katastrophen weltweit<br>
<b>H2</b> (Folie 17): Suchen, Temperatur Deutschland und weltweit, Katastrophen Deutschland und restliche Welt<br>
Vergleich zweier Effekte: Wald-Test auf die Differenz
</div>
<div class="credit" style="left:64px">Code: src/08_timeseries.py; Einstellungen: config/settings.yaml (ts_lags, ts_trend_df = 6, ts_hac_lags = 6)</div>
