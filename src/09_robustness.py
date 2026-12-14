"""Robustness checks of the H1 and H2 results (#14).

The H1 and H2 models of src/08_timeseries.py (same detrending, lags, Newey-West, Wald tests and rules)
are re-fitted with one change at a time. H1 / H2 count as supported only if the result holds here (#2, #14).

Input : data/processed/panel_monthly.csv               (src/06_merge.py), group "all"
        data/raw/trends/check/A_term_klimawandel_2.csv   (second Trends export, #4; variants skipped if missing)
Output: results/5_evaluation/tables/09_robustness.csv   (one row per variant x hypothesis x measure x test,
                                                         effect with confidence interval, rule verdict)
        results/5_evaluation/figures/09_robustness.png  (key effect per variant with CI; filled = rule holds)
        results/5_evaluation/tables/09_temperature_correlation.csv (German vs. global anomaly after detrending)

Variants (H1 and H2 unless noted)
- main:                 the models as in 08_timeseries.py (Trends spike kept, data.md)
- spike_interpolated:   spike month of the Trends series (trends_spikes) replaced by the mean of the
                        month before and after (PR #42 review)
- no_spike_months:      the Trends spike months (spike_months) left out of every series
- trends_reexport:      the second export of the Klimawandel search term instead of the first,
                        also with its spike interpolated (trends_reexport_interpolated)
- trends_klima:         Google topic "Klima" instead of the search term, with a break dummy from
                        trends_break_month removed together with trend and season
- trends_klimaschutz:   Google topic "Klimaschutz" instead of the search term, also with its spike
                        interpolated (trends_klimaschutz_interpolated)
- temperature_de:       German instead of global temperature anomaly (H1 only; H2 already has both)
- disasters_deaths, disasters_affected: deaths or affected people instead of the event count
- no_lag0:              lags 1-3 only, so the same month cannot carry reverse influence (review of the paper)
- temperature_de_alone: H2 with the German temperature alone (no global anomaly), because the two
                        anomalies are correlated; rule: German effect positive and significant
Stance with the second-best method (#14) follows with H3, once the predictions exist.

python src/09_robustness.py
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "5_evaluation" / "tables"
FIGURES = ROOT / "results" / "5_evaluation" / "figures"
REEXPORT = ROOT / "data" / "raw" / "trends" / "check" / "A_term_klimawandel_2.csv"


def module(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "src" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


TS = module("08_timeseries")
S = TS.S


def h2_alone_rule(get: dict[str, dict]) -> bool:
    """H2 with the German temperature alone: its effect is positive and significant."""
    de = get["effect anomaly_de"]
    return bool(de["p"] < S["ts_alpha"] and de["estimate"] > 0)


# model key -> (predictors, Wald tests, rule, hypothesis written to the table)
MODELS = {"H1": (TS.H1_PREDS, TS.H1_TESTS, TS.h1_rule, "H1"),
          "H2": (TS.H2_PREDS, TS.H2_TESTS, TS.h2_rule, "H2"),
          "H2_de_alone": ([c for c in TS.H2_PREDS if c != "anomaly_global"],
                          {k: v for k, v in TS.H2_TESTS.items() if k.startswith("disasters")}, h2_alone_rule, "H2")}
LAGS = {"no_lag0": [1, 2, 3]}  # variants with other lags than ts_lags


def reexport() -> pd.Series | None:
    if not REEXPORT.exists():
        return None
    t = module("05_trends").read_export(REEXPORT)
    return t[t["term"] == S["ts_trends_term"]].set_index("month")["index"]


def interpolate(p: pd.DataFrame, values: pd.Series, term: str) -> pd.Series:
    """Trends series `values` (aligned with p) with the spike months of `term` (trends_spikes) replaced
    by the mean of the month before and the month after."""
    out = values.astype(float).copy()
    for m in S["trends_spikes"].get(term, []):
        i = p.index[p["month"] == m][0]
        out[i] = (values[i - 1] + values[i + 1]) / 2
    return out


def variants(p: pd.DataFrame) -> dict[str, tuple[pd.DataFrame, list[str], list[str]]]:
    """Variant name -> (panel with the changed columns, extra regressors of trends, hypotheses)."""
    both, term = ["H1", "H2"], S["ts_trends_term"]
    out = {"main": (p, [], both),
           "spike_interpolated": (p.assign(trends=interpolate(p, p["trends"], term)), [], both)}
    spike = p.copy()
    cols = list(TS.MEASURES.values()) + sorted(set(TS.H1_PREDS + TS.H2_PREDS))
    spike.loc[p["month"].isin(S["spike_months"]), cols] = np.nan
    out["no_spike_months"] = (spike, [], both)
    second = reexport()
    if second is not None:
        t = pd.Series(p["month"].map(second).to_numpy(), index=p.index)
        out["trends_reexport"] = (p.assign(trends=t), [], both)
        out["trends_reexport_interpolated"] = (p.assign(trends=interpolate(p, t, term)), [], both)
    klima = p.assign(trends=p["Klima"], trends_break=(p["month"] >= S["trends_break_month"]).astype(float))
    out["trends_klima"] = (klima, ["trends_break"], both)
    out["trends_klimaschutz"] = (p.assign(trends=p["Klimaschutz"]), [], both)
    out["trends_klimaschutz_interpolated"] = (p.assign(trends=interpolate(p, p["Klimaschutz"], "Klimaschutz")),
                                              [], both)
    out["temperature_de"] = (p.assign(anomaly_global=p["anomaly_de"]), [], ["H1"])
    out["temperature_de_alone"] = (p, [], ["H2_de_alone"])
    out["no_lag0"] = (p, [], both)
    for alt in ("deaths", "affected"):
        if alt != S["ts_disaster_measure"]:
            d = {f"disasters_{r}": np.log1p(p[f"{alt}_{r}"]) for r in ("de", "row", "global")}
            out[f"disasters_{alt}"] = (p.assign(**d), [], both)
    return out


def figure(out: pd.DataFrame) -> None:
    """Key effect per variant with its confidence interval: Trends for H1, German temperature for H2.
    One colour per attention measure; filled marker = the rule holds, hollow = it does not."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    key = {"H1": ("effect trends", "H1: Google Trends effect"),
           "H2": ("effect anomaly_de", "H2: German temperature effect")}
    variants = list(dict.fromkeys(out["variant"]))
    fig, axes = plt.subplots(1, 2, figsize=(9, 0.32 * len(variants) + 1.2), sharey=True)
    for ax, (h, (test, title)) in zip(axes, key.items()):
        for j, y in enumerate(TS.MEASURES.values()):
            d = out[(out["hypothesis"] == h) & (out["y"] == y) & (out["test"] == test)].set_index("variant")
            for i, v in enumerate(variants):
                if v not in d.index:
                    continue
                r, pos = d.loc[v], i + (j - 0.5) * 0.3
                ax.plot([r["ci_low"], r["ci_high"]], [pos, pos], color=TS.COLORS[j], lw=2, solid_capstyle="round")
                ax.plot(r["estimate"], pos, "o", ms=6, mec=TS.COLORS[j], mew=1.5,
                        mfc=TS.COLORS[j] if r["supported"] else TS.ps.L["surface"],
                        label=TS.LABELS[y] if i == 0 else None)
        ax.axvline(0, color=TS.ps.L["axis"], lw=1)
        ax.set_title(title, fontsize=9, loc="left")
        ax.set_xlabel("standardized effect, 95 % CI", fontsize=8)
        ax.tick_params(labelsize=8)
        ax.grid(axis="x", color=TS.ps.L["grid"], lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_yticks(range(len(variants)), [v.replace("_", " ") for v in variants])
    axes[0].invert_yaxis()
    handles = [plt.Line2D([], [], color=c, marker="o", lw=2, ms=6, mec=c, mfc=c) for c in TS.COLORS]
    handles.append(plt.Line2D([], [], color=TS.ps.L["ink_2"], marker="o", lw=0, ms=6, mfc=TS.ps.L["surface"], mew=1.5))
    fig.legend(handles, [TS.LABELS[y] for y in TS.MEASURES.values()] + ["hollow = rule does not hold"],
               loc="upper center", ncol=3, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.35 / fig.get_figheight()))
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / "09_robustness.png", dpi=200)
    plt.close(fig)


def main() -> None:
    p = TS.load()
    TABLES.mkdir(parents=True, exist_ok=True)
    if not REEXPORT.exists():
        print(f"{REEXPORT.relative_to(ROOT)} missing: variants trends_reexport* skipped")
    rows = []
    lags = S["ts_lags"]
    for name, (frame, extra, hyps) in variants(p).items():
        cols = sorted(set().union(*(MODELS[h][0] for h in hyps)))
        z = TS.adjust(frame, ["trends"], extra).join(
            TS.adjust(frame, list(TS.MEASURES.values()) + [c for c in cols if c != "trends"]))
        if name == "main":
            r = z["anomaly_de"].corr(z["anomaly_global"])
            pd.DataFrame([{"r": r, "n": int(z[["anomaly_de", "anomaly_global"]].dropna().shape[0])}]).to_csv(
                TABLES / "09_temperature_correlation.csv", index=False)
            print(f"German vs. global anomaly after detrending: r = {r:.3f}")
        S["ts_lags"] = LAGS.get(name, lags)  # read by TS.design and TS.contrast
        for h in hyps:
            preds, tests, rule, label = MODELS[h]
            for y in TS.MEASURES.values():
                _, t = TS.model(z, label, y, preds, tests)
                ok = rule({r["test"]: r for r in t})
                rows += [{"variant": name, "hypothesis": label, "y": y, "test": r["test"], "estimate": r["estimate"],
                          "ci_low": r["ci_low"], "ci_high": r["ci_high"], "p": r["p"], "n": r["n"],
                          "supported": ok} for r in t]
        S["ts_lags"] = lags
    out = pd.DataFrame(rows)
    out.to_csv(TABLES / "09_robustness.csv", index=False)
    figure(out)
    keep = out["test"].isin(["effect trends", "effect anomaly_de", "temperature: DE - global"])
    print(out[keep].drop(columns="p").round(3).to_string(index=False))
    verdicts = out.drop_duplicates(["variant", "hypothesis", "y"]).pivot(
        index="variant", columns=["hypothesis", "y"], values="supported")
    print("\nrule holds:\n" + verdicts.to_string())
    print(f"wrote {(TABLES / '09_robustness.csv').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
