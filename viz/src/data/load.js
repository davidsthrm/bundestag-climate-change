// Dashboard data, read at build time from the tables of src/07_dashboard_tables.py (committed in results/).
// Rebuilds the object the page and charts.js expect: meta, monthly, correlations, party_year, ...
import monthly from "../../../results/2_data_understanding/tables/07_monthly.csv?raw";
import correlations from "../../../results/2_data_understanding/tables/07_correlations.csv?raw";
import partyYear from "../../../results/2_data_understanding/tables/07_party_year.csv?raw";
import partyTotal from "../../../results/2_data_understanding/tables/07_party_total.csv?raw";
import govYear from "../../../results/2_data_understanding/tables/07_gov_year.csv?raw";
import lp from "../../../results/2_data_understanding/tables/07_lp.csv?raw";
import role from "../../../results/2_data_understanding/tables/07_role.csv?raw";
import keywordsYear from "../../../results/2_data_understanding/tables/07_keywords_year.csv?raw";

const NUMBER = /^-?\d+(\.\d+)?(e-?\d+)?$/i;

// CSV as written by pandas: header row, comma-separated, quotes only around fields with commas or quotes.
// Empty field -> null, numeric field -> number (so "2004-01" stays a string).
export function parseCsv(text) {
  const rows = [];
  let row = [], field = "", quoted = false;
  text = text.replace(/^﻿/, "");
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"' && text[i + 1] === '"') { field += '"'; i++; }
      else if (c === '"') quoted = false;
      else field += c;
    } else if (c === '"') quoted = true;
    else if (c === ",") { row.push(field); field = ""; }
    else if (c === "\n" || c === "\r") {
      if (c === "\r" && text[i + 1] === "\n") i++;
      row.push(field); rows.push(row); row = []; field = "";
    } else field += c;
  }
  if (field !== "" || row.length) { row.push(field); rows.push(row); }
  const [header, ...body] = rows;
  return body.map((r) => Object.fromEntries(header.map((h, j) => {
    const v = r[j] ?? "";
    return [h, v === "" ? null : NUMBER.test(v) ? Number(v) : v];
  })));
}

const m = parseCsv(monthly);
const kw = parseCsv(keywordsYear);
const sum = (key) => m.reduce((a, d) => a + (d[key] ?? 0), 0);
const terms = (group) => [...new Set(kw.filter((d) => d.group === group).map((d) => d.term))];
const fixed = new Set(["share", "speech_share", "anomaly_de", "anomaly_global"]);

const data = {
  meta: {
    sentences: sum("sentences"),
    speeches: sum("speeches"),
    climate_sentences: sum("climate"),
    energy_sentences: sum("energy"),
    sceptic_sentences: sum("sceptic"),
    main_topic_speeches: sum("main_topic"),
    first_month: m[0].month,
    last_month: m[m.length - 1].month,
    n_months: m.length,
    session_months: m.filter((d) => d.sentences != null).length,
    keywords: { core: terms("core"), energy: terms("energy"), sceptic_markers: terms("sceptic_markers") },
    trend_terms: Object.keys(m[0]).filter((c) => !fixed.has(c) && `${c}_12m` in m[0]).sort(),
  },
  monthly: m,
  correlations: parseCsv(correlations),
  party_year: parseCsv(partyYear),
  party_total: parseCsv(partyTotal),
  gov_year: parseCsv(govYear),
  lp: parseCsv(lp),
  role: parseCsv(role),
  keywords_year: kw,
};

export default data;
