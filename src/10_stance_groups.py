"""H3: stance (pro / neutral / contra) by party and by government vs. opposition (#11, H3).

Input : data/interim/windows_stance.parquet          (src/03_stance.py)
        data/processed/predictions/<method>.csv         (every method file that exists: lexicon, tfidf,
                                                          embeddings, llm; contract in docs/context/data.md)
Output: results/4_modeling/tables/10_stance_shares.csv  (share of each label per method x group, with CI)
        results/4_modeling/tables/10_stance_tests.csv   (permutation tests and Cramér's V per method)
        results/4_modeling/figures/10_stance_party.png  (label shares per party, one panel per method)

Rules (docs/context/methods.md, "Stance")
- Unit: window; windows without a valid label are left out and counted.
- Groups: the parliamentary groups in gold_parties, all others (fraktionslos, BSW) as "other";
  side = government parties / opposition on the speech date (party_in_government).
- Windows of one speech are not independent, so the speech is the unit of resampling:
  95 % CI of every share by a cluster bootstrap over speeches (h3_bootstrap resamples), tests by
  permutation of whole speeches (h3_permutations).
- Party: chi-square statistic of party x label, party labels permuted across speeches.
- Government vs. opposition: (1) all parties, side permuted across speeches; (2) within party, only the
  parties that were on both sides, side permuted across the speeches of the same party (party held
  fixed, because AfD and DIE LINKE were always in opposition).
- Effect size: Cramér's V of the observed table.

python src/10_stance_groups.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import yaml

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import plot_style as ps  # noqa: E402

ps.apply()

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = ROOT / "data" / "interim" / "windows_stance.parquet"
PRED = ROOT / "data" / "processed" / "predictions"
TABLES = ROOT / "results" / "4_modeling" / "tables"
FIGURES = ROOT / "results" / "4_modeling" / "figures"
S = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))
METHODS = ["lexicon", "tfidf", "embeddings", "llm"]
LABELS = ["pro", "neutral", "contra"]
SIDES = {True: "Government parties", False: "Opposition"}


def load(method: str) -> pd.DataFrame:
    win = pd.read_parquet(WINDOWS, columns=["window_id", "speech_id", "party", "party_in_government"])
    pred = pd.read_csv(PRED / f"{method}.csv", usecols=["window_id", "label"])
    d = win.merge(pred, on="window_id", how="left")
    d["group"] = d["party"].where(d["party"].isin(S["gold_parties"]), "other")
    d["side"] = d["party_in_government"].map(SIDES)
    missing, invalid = d["label"].isna().sum(), (~d["label"].isin(LABELS) & d["label"].notna()).sum()
    print(f"{method}: {len(d) - missing:,} of {len(d):,} windows labelled, {invalid} without a valid label")
    return d[d["label"].isin(LABELS)].reset_index(drop=True)


def per_speech(d: pd.DataFrame, key: str) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """Label counts per speech (speeches x 3) and the speech's group code for `key`."""
    counts = pd.crosstab(d["speech_id"], d["label"]).reindex(columns=LABELS, fill_value=0)
    group = d.groupby("speech_id")[key].first().loc[counts.index]
    codes, names = pd.factorize(group, sort=True)
    return counts.to_numpy(), codes, list(names)


def table(counts: np.ndarray, codes: np.ndarray, k: int) -> np.ndarray:
    out = np.zeros((k, counts.shape[1]))
    np.add.at(out, codes, counts)
    return out


def chi2(t: np.ndarray) -> float:
    t = t[t.sum(1) > 0][:, t.sum(0) > 0]
    e = t.sum(1, keepdims=True) * t.sum(0, keepdims=True) / t.sum()
    return float(((t - e) ** 2 / e).sum())


def cramers_v(t: np.ndarray) -> float:
    t = t[t.sum(1) > 0][:, t.sum(0) > 0]
    return float(np.sqrt(chi2(t) / (t.sum() * (min(t.shape) - 1))))


def permutation_test(counts, codes, k, strata=None, rng=None) -> tuple[float, float, float]:
    """Chi-square, Cramér's V and permutation p (codes shuffled across speeches, within strata if given)."""
    observed = table(counts, codes, k)
    stat, hits = chi2(observed), 0
    blocks = [np.arange(len(codes))] if strata is None else [np.flatnonzero(strata == s) for s in np.unique(strata)]
    for _ in range(S["h3_permutations"]):
        shuffled = codes.copy()
        for b in blocks:
            shuffled[b] = rng.permutation(codes[b])
        hits += chi2(table(counts, shuffled, k)) >= stat
    return stat, cramers_v(observed), (hits + 1) / (S["h3_permutations"] + 1)


def shares(d: pd.DataFrame, method: str, key: str, rng) -> list[dict]:
    """Label shares per group with a 95 % cluster-bootstrap CI over speeches."""
    rows = []
    for name, g in d.groupby(key):
        counts = pd.crosstab(g["speech_id"], g["label"]).reindex(columns=LABELS, fill_value=0).to_numpy()
        boot = []
        for _ in range(S["h3_bootstrap"]):
            c = counts[rng.integers(0, len(counts), len(counts))].sum(0)
            boot.append(c / c.sum())
        lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
        total = counts.sum(0)
        for i, label in enumerate(LABELS):
            rows.append({"method": method, "grouping": key, "group": name, "label": label,
                         "share": total[i] / total.sum(), "ci_low": lo[i], "ci_high": hi[i],
                         "windows": int(total.sum()), "speeches": len(counts)})
    return rows


def figure(sh: pd.DataFrame) -> None:
    methods = list(sh["method"].unique())
    order = S["gold_parties"] + ["other"]
    colors = ps.STANCE
    fig, axes = plt.subplots(1, len(methods), figsize=(5 * len(methods), 4.3), squeeze=False, sharey=True)
    for ax, m in zip(axes[0], methods):
        p = sh[(sh["method"] == m) & (sh["grouping"] == "group")].pivot(index="group", columns="label", values="share")
        p = p.reindex([o for o in order if o in p.index])[LABELS]
        left = np.zeros(len(p))
        for label in LABELS:
            ax.barh(p.index, p[label], left=left, color=colors[label], label=label, edgecolor=ps.L["surface"], linewidth=1)
            left += p[label].to_numpy()
        ax.invert_yaxis()
        ax.set_xlim(0, 1)
        ax.set_title(m.upper() if m == "llm" else m)
        ax.set_xlabel("share of windows")
    fig.legend(*axes[0][0].get_legend_handles_labels(), loc="lower center", ncol=3, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(FIGURES / "10_stance_party.png", dpi=200)


def main() -> None:
    methods = [m for m in METHODS if (PRED / f"{m}.csv").exists()]
    if not methods:
        raise SystemExit(f"no prediction file in {PRED.relative_to(ROOT)}")
    rng = np.random.default_rng(S["h3_seed"])
    share_rows, test_rows = [], []
    for m in methods:
        d = load(m)
        for key in ("group", "side"):
            share_rows += shares(d, m, key, rng)
        for key, test in (("group", "party"), ("side", "government vs. opposition")):
            counts, codes, names = per_speech(d, key)
            stat, v, p = permutation_test(counts, codes, len(names), rng=rng)
            test_rows.append({"method": m, "test": test, "chi2": stat, "cramers_v": v, "p": p,
                              "windows": int(counts.sum()), "speeches": len(counts)})
        both = d.groupby("party")["side"].nunique()
        both = both[both == 2].index
        w = d[d["party"].isin(both)]
        counts, codes, _ = per_speech(w, "side")
        party = pd.factorize(w.groupby("speech_id")["party"].first().loc[
            pd.crosstab(w["speech_id"], w["label"]).index])[0]
        stat, v, p = permutation_test(counts, codes, 2, strata=party, rng=rng)
        test_rows.append({"method": m, "test": f"government vs. opposition within party ({', '.join(both)})",
                          "chi2": stat, "cramers_v": v, "p": p, "windows": int(counts.sum()), "speeches": len(counts)})
        share_rows += shares(w.assign(party_side=w["party"] + " | " + w["side"]), m, "party_side", rng)
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    sh, te = pd.DataFrame(share_rows), pd.DataFrame(test_rows)
    sh.to_csv(TABLES / "10_stance_shares.csv", index=False)
    te.to_csv(TABLES / "10_stance_tests.csv", index=False)
    figure(sh)
    print(te.round(4).to_string(index=False))
    print(sh.pivot_table(index=["method", "grouping", "group"], columns="label", values="share")[LABELS].round(3).to_string())
    print(f"wrote {TABLES.relative_to(ROOT)}/10_*.csv and {FIGURES.relative_to(ROOT)}/10_stance_party.png")


if __name__ == "__main__":
    main()
