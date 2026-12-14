"""Stance per window: pro climate action / neutral / contra.

Builds the windows (#32) and the gold set (#6, #7). The classifiers are separate scripts
(03b_stance_baseline.py, 03c_stance_embeddings.py, ...); every method writes
data/processed/predictions/<method>.csv (window_id, method, label), see docs/context/data.md.

Window rules (docs/context/decisions.md, "Units of analysis"; values in config/settings.yaml):
- hit sentence ± stance_context_window sentences of the same speech. Positions count speech
  sentences only, ordered by seq_no (interjections are not in sentences.parquet).
- Windows are merged only if they share a sentence; adjacent windows stay apart.
- Merged windows longer than stance_max_window are split into ceil(n / max) chunks of nearly
  equal length, larger first (9 -> 5 + 4, not 7 + 2), so every chunk keeps a hit sentence.
- window_id = <speech_id>_<seq_no of the first sentence>.

Input : data/interim/sentences_relevant.parquet
Output: data/interim/windows_stance.parquet
        results/3_data_preparation/tables/03_windows_party_lp.csv
        annotation/03_gold_sample.csv, 03_gold_annotator_1.csv, 03_gold_annotator_2.csv (only with --gold)
        results/3_data_preparation/tables/03_gold_kappa.csv, 03_gold_confusion.csv,
        annotation/03_gold_disagreements.xlsx (only with --kappa)
        annotation/03_gold_final.csv, results/3_data_preparation/tables/03_gold_split.csv (only with --final)

python src/03_stance.py          # build the windows
python src/03_stance.py --gold   # gold-set sample from the windows (gold_* in settings.yaml), one file per annotator
python src/03_stance.py --kappa  # Cohen's kappa of the two annotator files and the disagreements to resolve (#7)
python src/03_stance.py --final  # final gold labels (agreed + label_final) and the train/test split (#7)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data" / "interim" / "sentences_relevant.parquet"
OUT = ROOT / "data" / "interim" / "windows_stance.parquet"
TABLES = ROOT / "results" / "3_data_preparation" / "tables"
GOLD = ROOT / "annotation" / "03_gold_sample.csv"
GOLD_ANNOTATORS = [ROOT / "annotation" / f"03_gold_annotator_{i}.csv" for i in (1, 2)]
DISAGREE = ROOT / "annotation" / "03_gold_disagreements.xlsx"
GOLD_FINAL = ROOT / "annotation" / "03_gold_final.csv"
LABELS = ["pro", "neutral", "contra"]
SETTINGS = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))
CONTEXT, MAX = SETTINGS["stance_context_window"], SETTINGS["stance_max_window"]
SPEECH = ["speech_id", "date", "month", "lp", "party", "party_in_government", "role", "main_topic"]
COLS = SPEECH + ["seq_no", "text", "relevant", "matched", "energy", "sceptic"]


def spans(hits: list[int], n: int) -> list[tuple[int, int]]:
    """(first, last) positions of the windows of one speech with n sentences and sorted hit positions."""
    merged: list[list[int]] = []
    for p in hits:
        a, b = max(0, p - CONTEXT), min(n - 1, p + CONTEXT)
        if merged and a <= merged[-1][1]:  # shares a sentence with the previous window
            merged[-1][1] = b
        else:
            merged.append([a, b])
    out = []
    for a, b in merged:
        k = math.ceil((b - a + 1) / MAX)
        base, extra = divmod(b - a + 1, k)
        for i in range(k):  # the first `extra` chunks get one sentence more
            size = base + (i < extra)
            out.append((a, a + size - 1))
            a += size
    return out


def build(df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["speech_hits"] > 0].sort_values(["speech_id", "seq_no"])
    rows = []
    for sid, s in df.groupby("speech_id", sort=False):
        head = s.iloc[0]
        hits = [i for i, r in enumerate(s["relevant"].to_numpy()) if r]
        for a, b in spans(hits, len(s)):
            w = s.iloc[a:b + 1]
            h = w[w["relevant"]]
            assert len(h), f"window without hit sentence: {sid}, positions {a}-{b}"
            rows.append({
                "window_id": f"{sid}_{w['seq_no'].iloc[0]}",
                **{c: head[c] for c in SPEECH if c != "main_topic"},
                "seq_from": w["seq_no"].iloc[0], "seq_to": w["seq_no"].iloc[-1],
                "n_sentences": len(w), "n_hits": len(h),
                "hit_seq": ";".join(map(str, h["seq_no"])),
                "text": " ".join(w["text"]),
                "matched": ";".join(sorted({t for m in h["matched"] for t in m.split(";")})),
                "energy": bool(w["energy"].any()), "sceptic": bool(w["sceptic"].any()),
                "main_topic": bool(head["main_topic"]),
            })
    win = pd.DataFrame(rows)
    assert win["window_id"].is_unique
    assert win["n_hits"].sum() == df["relevant"].sum(), "every hit sentence is in exactly one window"
    assert win["n_sentences"].max() <= MAX
    return win


def table(win: pd.DataFrame) -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    t = (win.groupby(["party", "lp"], dropna=False)
         .agg(n_windows=("window_id", "size"), n_hits=("n_hits", "sum"),
              mean_sentences=("n_sentences", "mean"), n_sceptic=("sceptic", "sum"))
         .round(2).reset_index())
    t.to_csv(TABLES / "03_windows_party_lp.csv", index=False)


def gold() -> None:
    """Gold-set sample: gold_per_party windows for each party in gold_parties, spread evenly over the
    terms the party has windows in (left-over windows go to the terms with the most windows), plus
    gold_other windows of all other parties. weight = windows in the stratum / windows drawn from it.
    The annotator files hold only id, text and an empty label, in the same shuffled order."""
    if any(f.exists() and pd.read_csv(f)["label"].notna().any() for f in GOLD_ANNOTATORS):
        sys.exit("the annotator files already contain labels; delete them by hand to draw a new sample")
    s, seed = SETTINGS, SETTINGS["gold_seed"]
    win = pd.read_parquet(OUT)
    main_party = win["party"].isin(s["gold_parties"])
    parts = []
    for party, w in win[main_party].groupby("party"):
        per_lp = w.groupby("lp").size().sort_values(ascending=False, kind="stable")
        base, extra = divmod(s["gold_per_party"], len(per_lp))
        for i, (lp, n) in enumerate(per_lp.items()):
            k = base + (i < extra)
            parts.append(w[w["lp"] == lp].sample(k, random_state=seed).assign(stratum=f"{party} {lp}", weight=n / k))
    other = win[~main_party]
    parts.append(other.sample(s["gold_other"], random_state=seed)
                 .assign(stratum="other", weight=len(other) / s["gold_other"]))
    g = pd.concat(parts).sample(frac=1, random_state=seed)  # mixed, so party and term are not in blocks
    g["weight"] = g["weight"].round(2)
    g[["window_id", "stratum", "weight", "speech_id", "date", "lp", "party", "party_in_government", "role",
       "n_sentences", "sceptic", "text"]].to_csv(GOLD, index=False)
    for f in GOLD_ANNOTATORS:
        g[["window_id", "text"]].rename(columns={"window_id": "id"}).assign(label="").to_csv(f, index=False)
    print(f"wrote {GOLD.relative_to(ROOT)} and {len(GOLD_ANNOTATORS)} annotator files: {len(g)} windows")
    print("per party:", g["party"].value_counts().to_dict())


def cohen(a: pd.Series, b: pd.Series) -> float:
    """Cohen's kappa of two label series: (observed - expected agreement) / (1 - expected)."""
    p_o = (a == b).mean()
    p_e = sum(a.eq(k).mean() * b.eq(k).mean() for k in set(a) | set(b))
    return (p_o - p_e) / (1 - p_e)


def annotations() -> pd.DataFrame:
    """Both annotator files side by side: id, text, label_1, label_2 (all rows labelled)."""
    a, b = (pd.read_csv(f, sep=None, engine="python")[["id", "text", "label"]] for f in GOLD_ANNOTATORS)
    g = a.rename(columns={"label": "label_1"}).merge(b[["id", "label"]].rename(columns={"label": "label_2"}),
                                                     on="id", how="outer", validate="1:1")
    for c in ("label_1", "label_2"):
        g[c] = g[c].astype("string").str.strip().str.lower()
        bad = g[~g[c].isin(LABELS)]
        if len(bad):
            sys.exit(f"{len(bad)} rows without a valid {c} ({', '.join(LABELS)}), e.g. {bad['id'].iloc[0]}")
    return g


def write_disagreements(d: pd.DataFrame) -> None:
    """Disagreements as an Excel sheet: wrapped text, label_final next to the two labels with a drop-down,
    reason_final for the short reason of the joint decision."""
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    d = d[["id", "label_1", "label_2", "text"]].assign(label_final="", reason_final="")[
        ["id", "label_1", "label_2", "label_final", "text", "reason_final"]]
    with pd.ExcelWriter(DISAGREE, engine="openpyxl") as xl:
        d.to_excel(xl, index=False, sheet_name="disagreements")
        ws = xl.sheets["disagreements"]
        for col, width in zip("ABCDEF", (22, 10, 10, 12, 110, 60)):
            ws.column_dimensions[col].width = width
        top, wrap = Alignment(vertical="top"), Alignment(vertical="top", wrap_text=True)
        for cell in ws[1]:
            cell.font = Font(bold=True)
        for r, text in enumerate(d["text"], start=2):
            for cell in ws[r]:
                cell.alignment = wrap if cell.column_letter in "EF" else top
            ws[f"D{r}"].fill = PatternFill("solid", fgColor="FFF2CC")
            ws.row_dimensions[r].height = 15 * math.ceil(len(text) / 120)  # Excel does not fit wrapped rows itself
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
        dv = DataValidation(type="list", formula1='"' + ",".join(LABELS) + '"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"D2:D{len(d) + 1}")


def kappa() -> None:
    """Agreement of the two independent annotations: kappa overall and per class (class vs. the rest),
    the confusion table, and the disagreements as a sheet for the joint decision (label_final)."""
    g = annotations()
    rows = [("all", len(g), (g["label_1"] == g["label_2"]).mean(), cohen(g["label_1"], g["label_2"]), None, None)]
    for k in LABELS:
        x, y = g["label_1"].eq(k), g["label_2"].eq(k)
        rows.append((k, len(g), (x == y).mean(), cohen(x, y), x.sum(), y.sum()))
    out = pd.DataFrame(rows, columns=["subset", "n", "agreement", "kappa", "n_annotator_1", "n_annotator_2"])
    out[["n_annotator_1", "n_annotator_2"]] = out[["n_annotator_1", "n_annotator_2"]].astype("Int64")
    out.round(3).to_csv(TABLES / "03_gold_kappa.csv", index=False)
    conf = pd.crosstab(g["label_1"], g["label_2"]).reindex(index=LABELS, columns=LABELS, fill_value=0)
    conf.to_csv(TABLES / "03_gold_confusion.csv", index_label="annotator_1 \\ annotator_2")
    print(out.round(3).to_string(index=False))
    print("\nrows annotator 1, columns annotator 2:\n" + conf.to_string())
    if DISAGREE.exists() and pd.read_excel(DISAGREE)["label_final"].notna().any():
        sys.exit(f"\n{DISAGREE.relative_to(ROOT)} already has final labels; not overwritten")
    d = g[g["label_1"] != g["label_2"]]
    write_disagreements(d)
    print(f"\nwrote {DISAGREE.relative_to(ROOT)}: {len(d)} disagreements, decide label_final together")


def final() -> None:
    """Final gold labels: the shared label where both agree, label_final from the disagreement sheet
    otherwise. Stops if contra stays below gold_contra_min (top-up rule in methods.md). Then the
    train/test split, stratified by label x party (gold_test_share, gold_split_seed): each party keeps
    its label mix in both halves; label x party cells with a single window are pooled into one cell."""
    from sklearn.model_selection import train_test_split
    g = annotations()
    d = pd.read_excel(DISAGREE)[["id", "label_final"]]
    d["label_final"] = d["label_final"].astype("string").str.strip().str.lower()
    if not d["label_final"].isin(LABELS).all():
        sys.exit(f"{(~d['label_final'].isin(LABELS)).sum()} rows in {DISAGREE.relative_to(ROOT)} "
                 f"have no valid label_final ({', '.join(LABELS)})")
    g = g.merge(d, on="id", how="left", validate="1:1")
    if (g["label_final"].isna() != (g["label_1"] == g["label_2"])).any():
        sys.exit(f"{DISAGREE.relative_to(ROOT)} does not match the annotator files; run --kappa again")
    g["label"] = g["label_final"].fillna(g["label_1"])
    n_contra = (g["label"] == "contra").sum()
    if n_contra < SETTINGS["gold_contra_min"]:
        sys.exit(f"only {n_contra} contra windows (< {SETTINGS['gold_contra_min']}): top-up first (methods.md)")
    g = g.rename(columns={"id": "window_id"}).merge(pd.read_csv(GOLD)[["window_id", "party"]], on="window_id",
                                                     how="left", validate="1:1")
    cell = g["label"] + "|" + g["party"]
    cell = cell.where(cell.map(cell.value_counts()) >= 2, "rest")  # e.g. a single pro window of a party
    if (cell == "rest").sum() == 1:  # a pool of one cannot be split either: it joins the largest cell
        cell = cell.replace("rest", cell.value_counts().idxmax())
    train, _ = train_test_split(g["window_id"], test_size=SETTINGS["gold_test_share"], stratify=cell,
                                random_state=SETTINGS["gold_split_seed"])
    g["split"] = g["window_id"].isin(train).map({True: "train", False: "test"})
    g[["window_id", "label", "split"]].to_csv(GOLD_FINAL, index=False)
    by = {"label": g["label"], "party": g["party"], "label x party": g["label"] + "|" + g["party"]}
    t = pd.concat([pd.crosstab(v, g["split"]).rename_axis("value").reset_index().assign(by=k)
                   for k, v in by.items()])
    t = t[["by", "value", "train", "test"]]
    t.to_csv(TABLES / "03_gold_split.csv", index=False)
    print(f"wrote {GOLD_FINAL.relative_to(ROOT)}: {len(g)} windows, {n_contra} contra\n" + t.to_string(index=False))


def main() -> None:
    if "--gold" in sys.argv:
        return gold()
    if "--kappa" in sys.argv:
        return kappa()
    if "--final" in sys.argv:
        return final()
    df = pd.read_parquet(IN, columns=COLS + ["speech_hits"])
    print(f"read {IN.relative_to(ROOT)}: {len(df):,} sentences, {df['relevant'].sum():,} relevant")
    win = build(df)
    win.to_parquet(OUT, index=False)
    table(win)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(win):,} windows in {win['speech_id'].nunique():,} speeches, "
          f"{win['n_sentences'].sum():,} sentences")
    print("sentences per window:", win["n_sentences"].value_counts().sort_index().to_dict())
    print("windows per lp:", win.groupby("lp").size().to_dict())


if __name__ == "__main__":
    main()
