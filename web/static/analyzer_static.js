// Speech analyzer on GitHub Pages: answers the calls of analyzer.html from the files that
// `python web/server.py --export` writes (index + one file per month), without a server and without speaker names.
const analyzerFiles = {};
function analyzerFile(name) {
  return analyzerFiles[name] ||= (async () => {
    const r = await fetch(`analyzer/${name}.json.gz`);
    if (!r.ok) throw new Error(`analyzer/${name}.json.gz: HTTP ${r.status}`);
    const b = await r.blob(), head = new Uint8Array(await b.slice(0, 2).arrayBuffer());
    const packed = head[0] === 0x1f && head[1] === 0x8b;   // some hosts unpack .gz on the way
    return JSON.parse(await new Response(packed ? b.stream().pipeThrough(new DecompressionStream("gzip")) : b).text());
  })().catch(e => { delete analyzerFiles[name]; throw e; });
}

let analyzerIndex;
async function loadAnalyzerIndex() {
  if (analyzerIndex) return analyzerIndex;
  const d = await analyzerFile("index"), name = c => d.labels[+c] || "";
  const speeches = d.speeches.map(([date, lp, session, party, gov]) => ({ date, month: date.slice(0, 7), lp, session, party: d.parties[party], gov, passages: [] }));
  const byId = new Map(), rows = {};
  d.passages.forEach(([id, s, code]) => {   // code: one digit per method, then the label by hand
    const labels = Object.fromEntries(d.methods.map((m, i) => [m, name(code[i])])), month = speeches[s].month;
    const p = { id, speech: s, labels, gold: name(code[d.methods.length]), row: rows[month] = (rows[month] ?? -1) + 1 };
    speeches[s].passages.push(p); byId.set(id, p);
  });
  return analyzerIndex = { ...d, speeches, byId };
}
const analyzerPassage = ({ id, gold, labels }) => ({ id, gold, labels });

const ANALYZER_API = {
  analyzer: async () => (await loadAnalyzerIndex()).page,

  // same filters and order as Analyzer.api_passages in web/analyzer.py; speeches are stored newest first
  async passages(q) {
    const d = await loadAnalyzerIndex(), parties = q.party ? q.party.split("|") : null;
    const fits = p => (!q.label || p.labels[q.method] === q.label) && (q.only !== "disagree" || p.labels.llm !== p.labels.embeddings) && (q.only !== "gold" || p.gold);
    let found = d.speeches.map((s, i) => [i, s]).filter(([, s]) => (!parties || parties.includes(s.party)) && (q.gov == null || s.gov === q.gov)
      && (!q.lp || s.lp === q.lp) && (!q.from || s.month >= q.from) && (!q.to || s.month <= q.to))
      .map(([i, s]) => ({ i, s, passages: s.passages.filter(fits) })).filter(x => x.passages.length);
    const total = found.reduce((n, x) => n + x.passages.length, 0), speeches = found.length;
    if (q.sort === "old") found.sort((a, b) => a.s.date < b.s.date ? -1 : a.s.date > b.s.date ? 1 : a.i - b.i);
    if (q.sort === "most") found.sort((a, b) => b.passages.length - a.passages.length || a.i - b.i);
    const items = await Promise.all(found.slice(q.offset, q.offset + 30).map(async x => ({ speech: String(x.i), date: x.s.date, party: x.s.party,
      text: (await analyzerFile(x.s.month))[x.passages[0].row].s.join(" "), passages: x.passages.map(analyzerPassage) })));
    return { total, speeches, offset: q.offset, items };
  },

  async explain({ id }) {
    const d = await loadAnalyzerIndex(), p = d.byId.get(id);
    if (!p) throw new Error("unknown passage id");
    const s = d.speeches[p.speech], x = (await analyzerFile(s.month))[p.row], words = x.s.join(" ").split(/\s+/).filter(Boolean);
    const decision = ([label, second, ...proba]) => ({ label: d.labels[label], second: d.labels[second], proba: Object.fromEntries(d.labels.map((l, i) => [l, proba[i] / 1e4])) });
    return { id, date: s.date, party: s.party, gold: p.gold, split: d.train.some(t => t.id === id) ? "train" : "", labels: p.labels,
             speech: String(p.speech), in_speech: s.passages.map(analyzerPassage), lp: s.lp, session: s.session,
             pdf: `https://dserver.bundestag.de/btp/${s.lp}/${s.lp}${String(s.session).padStart(3, "0")}.pdf`,
             matched: x.m, sentences: x.s.map((text, i) => ({ text, relevant: x.r[i] === "1" })), lexicon: x.l,
             tfidf: { ...decision(x.t), words: words.map((w, i) => [w, x.w[i] * x.u]) },
             embeddings: { ...decision(x.e), mean_similarity: x.a,
                           examples: x.x.map(([toward, t, similarity]) => ({ toward: d.labels[toward], ...d.train[t], similarity, self: d.train[t].id === id })) } };
  },
};
