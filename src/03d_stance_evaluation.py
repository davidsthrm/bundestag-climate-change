"""Stance evaluation (#13): all methods on the same gold test split, with bootstrap CIs and an error sheet.

Rules (docs/context/methods.md, "Stance"; docs/context/decisions.md, success criteria)
- Every prediction file in data/processed/predictions/ is a method (lexicon, tfidf, embeddings, llm).
  A test window without a label counts as wrong.
- Scores on the 100 test windows: precision, recall and F1 per class, macro-F1 = mean of the three F1.
  Twice: unweighted on the sample, and weighted with the window weights as the estimate for all windows;
  the weighted one counts for the criteria. Weight = windows in the stratum / windows drawn from it,
  recomputed from the stratum counts (the sample CSV rounds to 2 decimals).
- 95 % CI: percentile bootstrap over the test windows (eval_bootstrap, eval_seed). Every test window
  comes from a different speech, so windows are independent units. The same draws serve every method,
  so the difference to the lexicon is a paired bootstrap.
- Criteria: best method macro-F1 >= 0.6 and above the lexicon baseline; for H1b pro and contra F1 >= 0.5.
- Error sheet: every test error per method, at most eval_max_errors (seeded sample), with an empty
  `category_draft` (first pass, by Claude) and an empty `category` (final, checked by an author), both
  from eval_error_categories; one category per error = the main difficulty of the window. The script
  never overwrites a sheet that has a category; --summarise counts the final categories.

Input : data/interim/windows_stance.parquet (stratum sizes), annotation/03_gold_final.csv,
        annotation/03_gold_sample.csv, data/processed/predictions/<method>.csv
Output: results/5_evaluation/tables/03d_scores.csv      (per method x weighting x class: P, R, F1, CI of F1)
        results/5_evaluation/tables/03d_vs_lexicon.csv  (paired difference of macro-F1 to the lexicon, CI)
        results/5_evaluation/tables/03d_confusion.csv   (gold x predicted counts per method)
        results/5_evaluation/tables/03d_criteria.csv    (success criteria per method)
        annotation/03d_errors.csv                       (error sheet, see above)
        results/5_evaluation/figures/03d_f1.png         (weighted F1 per method and class with CI, criteria lines)
        results/5_evaluation/figures/03d_confusion.png  (confusion matrix per method, shade = share of the gold row)
        results/5_evaluation/tables/03d_error_categories.csv (--summarise: category counts per method)
        results/5_evaluation/figures/03d_error_categories.png (--summarise: share of each category per method)

python src/03d_stance_evaluation.py
python src/03d_stance_evaluation.py --summarise
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import yaml
from matplotlib.colors import LinearSegmentedColormap
from sklearn.metrics import precision_recall_fscore_support

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import plot_style as ps  # noqa: E402

ps.apply()

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "results" / "5_evaluation" / "figures"
NAMES = {"lexicon": "lexicon", "tfidf": "TF-IDF", "embeddings": "embeddings", "llm": "LLM"}  # fixed plot order
INK, MUTED, GRID = ps.L["ink"], ps.L["ink_2"], ps.L["grid"]  # config/design.yaml
SHADE = LinearSegmentedColormap.from_list(  # one hue, light to dark: the Bundestag purple
    "shade", [ps.L["surface"], ps.C["bundestag"], ps.C["bundestag_2"]])
CLASS_COLOUR = {"macro": INK, "pro": ps.STANCE["pro"], "neutral": MUTED, "contra": ps.STANCE["contra"]}
WINDOWS = ROOT / "data" / "interim" / "windows_stance.parquet"
GOLD = ROOT / "annotation" / "03_gold_final.csv"
SAMPLE = ROOT / "annotation" / "03_gold_sample.csv"
PRED = ROOT / "data" / "processed" / "predictions"
TABLES = ROOT / "results" / "5_evaluation" / "tables"
ERRORS = ROOT / "annotation" / "03d_errors.csv"
LABELS = ["pro", "neutral", "contra"]
S = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))


def weights(sample: pd.DataFrame) -> pd.Series:
    """Window weight = windows in the stratum / windows drawn from it, as in 03_stance.py --gold."""
    win = pd.read_parquet(WINDOWS, columns=["party", "lp"])
    main = win["party"].isin(S["gold_parties"])
    size = {f"{p} {lp}": n for (p, lp), n in win[main].groupby(["party", "lp"]).size().items()}
    size["other"] = int((~main).sum())
    drawn = sample["stratum"].value_counts()
    w = sample["stratum"].map(lambda s: size[s] / drawn[s])
    assert (w.round(2) - sample["weight"]).abs().max() < 0.006, "weights do not match 03_gold_sample.csv"
    return w


def scores(y: np.ndarray, p: np.ndarray, w: np.ndarray | None) -> np.ndarray:
    """Rows pro, neutral, contra, macro; columns precision, recall, F1."""
    prf = np.array(precision_recall_fscore_support(y, p, labels=LABELS, sample_weight=w, zero_division=0)[:3]).T
    return np.vstack([prf, prf.mean(axis=0)])


def load() -> tuple[pd.DataFrame, dict[str, np.ndarray]]:
    sample = pd.read_csv(SAMPLE)
    sample["w"] = weights(sample)
    test = (pd.read_csv(GOLD).query("split == 'test'")
            .merge(sample[["window_id", "w", "party", "lp", "text"]], on="window_id", how="left", validate="1:1")
            .reset_index(drop=True))
    pred = {}
    for f in sorted(PRED.glob("*.csv")):
        p = pd.read_csv(f, usecols=["window_id", "label"]).set_index("window_id")["label"]
        pred[f.stem] = p.reindex(test["window_id"]).fillna("none").to_numpy()
        print(f"{f.stem}: {int((pred[f.stem] == 'none').sum())} of {len(test)} test windows without a label")
    assert pred, f"no prediction files in {PRED.relative_to(ROOT)}"
    return test, pred


def evaluate(test: pd.DataFrame, pred: dict[str, np.ndarray]) -> None:
    y, w = test["label"].to_numpy(), test["w"].to_numpy()
    rng = np.random.default_rng(S["eval_seed"])
    draws = rng.integers(0, len(test), size=(S["eval_bootstrap"], len(test)))
    point, boot = {}, {}
    for m, p in pred.items():
        for kind, wt in (("weighted", w), ("unweighted", None)):
            point[m, kind] = scores(y, p, wt)
            boot[m, kind] = np.array([scores(y[d], p[d], None if wt is None else wt[d])[:, 2] for d in draws])

    rows = []
    for (m, kind), s in point.items():
        lo, hi = np.percentile(boot[m, kind], [2.5, 97.5], axis=0)
        for i, c in enumerate(LABELS + ["macro"]):
            rows.append({"method": m, "weighting": kind, "class": c,
                         "precision": round(s[i, 0], 3), "recall": round(s[i, 1], 3), "f1": round(s[i, 2], 3),
                         "f1_ci_low": round(lo[i], 3), "f1_ci_high": round(hi[i], 3),
                         "n_gold": int((y == c).sum()) if c != "macro" else len(y)})
    sc = pd.DataFrame(rows)

    rows = []
    if "lexicon" in pred:
        for (m, kind), b in boot.items():
            if m == "lexicon":
                continue
            diff = b[:, 3] - boot["lexicon", kind][:, 3]
            lo, hi = np.percentile(diff, [2.5, 97.5])
            rows.append({"method": m, "weighting": kind,
                         "diff_macro_f1": round(point[m, kind][3, 2] - point["lexicon", kind][3, 2], 3),
                         "ci_low": round(lo, 3), "ci_high": round(hi, 3),
                         "share_resamples_not_above": round(float((diff <= 0).mean()), 4)})
    vs = pd.DataFrame(rows)

    conf = pd.concat([pd.crosstab(pd.Series(y, name="gold"), pd.Series(p, name="predicted"))
                      .reindex(index=LABELS, columns=LABELS + ["none"], fill_value=0)
                      .loc[:, lambda t: (t.columns != "none") | (t.sum() > 0)]
                      .stack().rename("n").reset_index().assign(method=m) for m, p in pred.items()])
    conf = conf[["method", "gold", "predicted", "n"]]

    rows = []
    for m in pred:
        s = point[m, "weighted"]
        d = vs.set_index(["method", "weighting"]).loc[(m, "weighted")] if m != "lexicon" and len(vs) else None
        rows.append({"method": m, "macro_f1": round(s[3, 2], 3), "macro_f1_ge_0_6": bool(s[3, 2] >= 0.6),
                     "above_lexicon": None if d is None else bool(d["diff_macro_f1"] > 0),
                     "above_lexicon_ci": None if d is None else bool(d["ci_low"] > 0),
                     "pro_f1": round(s[0, 2], 3), "contra_f1": round(s[2, 2], 3),
                     "h1b_pro_contra_ge_0_5": bool(s[0, 2] >= 0.5 and s[2, 2] >= 0.5)})
    crit = pd.DataFrame(rows)

    TABLES.mkdir(parents=True, exist_ok=True)
    for name, t in {"03d_scores": sc, "03d_vs_lexicon": vs, "03d_confusion": conf, "03d_criteria": crit}.items():
        t.to_csv(TABLES / f"{name}.csv", index=False)
    print(sc[sc["class"] == "macro"].to_string(index=False), vs.to_string(index=False), crit.to_string(index=False),
          sep="\n\n")
    f1_figure(sc)
    confusion_figure(conf)
    error_sheet(test, pred)


def ordered(methods) -> list[str]:
    return [m for m in NAMES if m in set(methods)] + sorted(set(methods) - set(NAMES))


def clean(ax) -> None:
    ax.tick_params(labelsize=8, length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)


def heat(ax, counts: pd.DataFrame, share: pd.DataFrame, vmax: float) -> None:
    """Cells shaded by share, labelled with the count (blank for 0)."""
    ax.imshow(share.to_numpy(dtype=float), cmap=SHADE, vmin=0, vmax=vmax, aspect="auto")
    for (i, j), n in np.ndenumerate(counts.to_numpy()):
        if n:
            r, g, b, _ = SHADE(share.iat[i, j] / vmax)
            dark = 0.2126 * r + 0.7152 * g + 0.0722 * b < 0.45  # white text on dark cells
            ax.text(j, i, int(n), ha="center", va="center", fontsize=8, color=ps.L["page"] if dark else INK)
    ax.set_xticks(np.arange(counts.shape[1] + 1) - 0.5, minor=True)
    ax.set_yticks(np.arange(counts.shape[0] + 1) - 0.5, minor=True)
    ax.grid(which="minor", color=ps.L["surface"], lw=2)  # gap between cells
    ax.tick_params(which="minor", length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.tick_params(labelsize=8, length=0)


def f1_figure(sc: pd.DataFrame) -> None:
    w = sc[sc["weighting"] == "weighted"].set_index(["method", "class"])
    methods = ordered(sc["method"])
    panels = [("macro", "macro-F1", 0.6), ("pro", "F1 pro", 0.5), ("neutral", "F1 neutral", None), ("contra", "F1 contra", 0.5)]
    # 2 x 2 panels: at text width in the paper the labels stay at about 7-9 pt
    fig, axes = plt.subplots(2, 2, figsize=(6.4, 2 * (0.42 * len(methods) + 1.0)), sharey=True, sharex=True)
    axes = axes.ravel()
    for ax, (c, title, line) in zip(axes, panels):
        col = CLASS_COLOUR[c]  # stance colour per class panel, ink for macro-F1
        for i, m in enumerate(methods):
            r = w.loc[(m, c)]
            ax.plot([r["f1_ci_low"], r["f1_ci_high"]], [i, i], color=col, lw=2, solid_capstyle="round")
            ax.plot(r["f1"], i, "o", ms=6, color=col)
            ax.annotate(f"{r['f1']:.2f}", (r["f1"], i), xytext=(0, 6), textcoords="offset points",
                        ha="center", fontsize=7, color=INK)
        if line is not None:
            ax.axvline(line, color=MUTED, lw=1, ls="--")
            ax.text(line, -0.75, f" criterion {line}", fontsize=7, color=MUTED, va="center")
        ax.set_title(title, fontsize=9, loc="left")
        ax.set_xlim(0, 1.03)
        ax.set_xticks(np.arange(0, 1.01, 0.2))
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        clean(ax)
    axes[0].set_yticks(range(len(methods)), [NAMES.get(m, m) for m in methods])
    axes[0].set_ylim(len(methods) - 0.5, -1.0)
    fig.supxlabel("F1 on the 100 gold test windows, weighted by window weights, with 95 % bootstrap CI", fontsize=8)
    fig.tight_layout()
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / "03d_f1.png", dpi=200)
    plt.close(fig)


def confusion_figure(conf: pd.DataFrame) -> None:
    methods = ordered(conf["method"])
    fig, axes = plt.subplots(1, len(methods), figsize=(2.2 * len(methods) + 0.8, 2.7), sharey=True, squeeze=False)
    for ax, m in zip(axes[0], methods):
        t = conf[conf["method"] == m].pivot(index="gold", columns="predicted", values="n")
        t = t.reindex(index=LABELS, columns=[c for c in LABELS + ["none"] if c in t.columns], fill_value=0)
        heat(ax, t, t.div(t.sum(axis=1), axis=0), 1.0)
        ax.set_xticks(range(t.shape[1]), t.columns)
        ax.set_title(NAMES.get(m, m), fontsize=9, loc="left")
        ax.set_xlabel("predicted", fontsize=8)
    axes[0][0].set_yticks(range(len(LABELS)), LABELS)
    axes[0][0].set_ylabel("gold", fontsize=8)
    fig.supxlabel("number of test windows; shade = share of the gold row", fontsize=8)
    fig.tight_layout()
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / "03d_confusion.png", dpi=200)
    plt.close(fig)


def category_figure(t: pd.DataFrame) -> None:
    methods = ordered(t["method"])
    cats = [c for c in S["eval_error_categories"] if c in set(t["category"])]
    n = t.pivot(index="category", columns="method", values="n").reindex(index=cats, columns=methods).fillna(0)
    share = n / n.sum()
    fig, ax = plt.subplots(figsize=(1.1 * len(methods) + 1.8, 0.3 * len(cats) + 1.1))
    heat(ax, n, share, float(share.to_numpy().max()))
    ax.set_xticks(range(len(methods)), [f"{NAMES.get(m, m)}\n{int(n[m].sum())} errors" for m in methods])
    ax.set_yticks(range(len(cats)), [c.replace("irony_polemic", "irony, polemic").replace("_", " ") for c in cats])
    ax.xaxis.tick_top()
    ax.set_xlabel("number of errors; shade = share of the method's errors", fontsize=8)
    fig.tight_layout()
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / "03d_error_categories.png", dpi=200)
    plt.close(fig)


def error_sheet(test: pd.DataFrame, pred: dict[str, np.ndarray]) -> None:
    if ERRORS.exists() and pd.read_csv(ERRORS)[["category_draft", "category"]].notna().any(axis=None):
        print(f"{ERRORS.relative_to(ROOT)} already has categories; not overwritten (delete it by hand to start over)")
        return
    parts = []
    for m, p in pred.items():
        e = test[p != test["label"].to_numpy()].assign(method=m, predicted=p[p != test["label"].to_numpy()])
        if len(e) > S["eval_max_errors"]:
            e = e.sample(S["eval_max_errors"], random_state=S["eval_seed"])
        parts.append(e)
    sheet = (pd.concat(parts).rename(columns={"label": "gold"})
             .assign(category_draft="", category="", note="")
             [["method", "window_id", "party", "lp", "gold", "predicted", "category_draft", "category", "note", "text"]]
             .sort_values(["method", "window_id"]))
    sheet.to_csv(ERRORS, index=False)
    print(f"wrote {ERRORS.relative_to(ROOT)}:", sheet["method"].value_counts().to_dict())


def summarise() -> None:
    sheet = pd.read_csv(ERRORS)
    unknown = set(sheet["category"].dropna()) - set(S["eval_error_categories"])
    assert not unknown, f"categories not in eval_error_categories: {unknown}"
    missing = sheet["category"].isna().sum()
    assert not missing, f"{missing} errors without a category in {ERRORS.relative_to(ROOT)}"
    t = (sheet.groupby(["method", "category"]).size().rename("n").reset_index()
         .assign(share=lambda d: (d["n"] / d.groupby("method")["n"].transform("sum")).round(3)))
    t.to_csv(TABLES / "03d_error_categories.csv", index=False)
    category_figure(t)
    print(t.to_string(index=False))


if __name__ == "__main__":
    if "--summarise" in sys.argv:
        summarise()
    else:
        evaluate(*load())
