"""H1b, tone over time (exploratory): does the pro share of the stance windows follow public attention or
the physical signal? (README.md, H1b; docs/context/decisions.md)

Input : data/processed/panel_monthly.csv (src/06_merge.py, with the <method>_* stance columns)
Output: results/4_modeling/tables/08c_h1b_tests.csv  (effects, Wald differences, H1 pattern per model)
        results/4_modeling/tables/08c_pro_share_periods.csv (pooled pro share and share of windows per
                                                       group before / from h1b_period_split, descriptive)
        results/4_modeling/figures/08c_pro_share.png (pro share over time: all monthly, parties quarterly)
        results/4_modeling/figures/08c_effects.png   (effects with confidence intervals per model)

Rules (the H1 model of src/08_timeseries.py, settings ts_* and h1b_*)
- Outcome: <method>_pro_share = pro windows / labelled windows. Months (all) and party-quarters with fewer
  than h1b_min_windows labelled windows have no value (a share of 3 windows is noise).
- All parties together: monthly, H1 model unchanged (spline trend + calendar months removed, z-scores,
  lags ts_lags, effect = sum of the lag coefficients, Newey-West ts_hac_lags, Wald tests Trends vs. each
  physical effect), for each method in h1b_methods; the first is the main result, the others a check.
- Within parties (h1b_parties, first method only): party-months are too sparse, so quarterly (fixed in
  advance, PR #19): label counts summed, Trends and temperature averaged, disaster events summed before
  log(1 + x); trend + calendar-quarter dummies removed; lags h1b_quarter_lags, Newey-West
  h1b_quarter_hac_lags.
- Exploratory: effects with (1 - ts_alpha) CIs and whether the H1 pattern holds (Trends effect
  significant, larger than both physical effects, both Wald differences significant); no "supported" claim.

python src/08c_h1b_tone.py
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import plot_style as ps  # noqa: E402

ps.apply()

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "4_modeling" / "tables"
FIGURES = ROOT / "results" / "4_modeling" / "figures"


def module(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "src" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


TS = module("08_timeseries")
S = TS.S
NAMES = {"llm": "LLM", "embeddings": "embeddings"}
INK, MUTED, GRID = ps.L["ink"], ps.L["ink_2"], ps.L["grid"]  # config/design.yaml
PRO = ps.STANCE["pro"]
PRED_COLOUR = {"trends": ps.C["trends"], "anomaly_global": ps.C["temperature"], "anomaly_de": ps.C["temperature_de"]}


def monthly(m: str) -> pd.DataFrame:
    p = TS.load("all")
    return p.assign(pro_share=p[f"{m}_pro_share"].where(p[f"{m}_windows"] >= S["h1b_min_windows"]))


def quarterly(group: str, m: str) -> pd.DataFrame:
    p = TS.load(group)
    p["quarter"] = pd.PeriodIndex(p["month"], freq="M").asfreq("Q")
    d = S["ts_disaster_measure"]
    q = p.groupby("quarter").agg(pro=(f"{m}_pro", lambda s: s.sum(min_count=1)),
                                 windows=(f"{m}_windows", lambda s: s.sum(min_count=1)),
                                 trends=("trends", "mean"), anomaly_global=("anomaly_global", "mean"),
                                 events=(f"{d}_global", "sum")).reset_index()
    q["month"] = q["quarter"].dt.start_time.dt.strftime("%Y-%m")  # TS.adjust: calendar dummies = quarters
    q["disasters_global"] = np.log1p(q["events"])
    q["pro_share"] = (q["pro"] / q["windows"]).where(q["windows"] >= S["h1b_min_windows"])
    return q


def fit(p: pd.DataFrame, lags: list[int], hac: int) -> list[dict]:
    keep = S["ts_lags"], S["ts_hac_lags"]
    S["ts_lags"], S["ts_hac_lags"] = lags, hac  # read by TS.design, TS.fit and TS.contrast
    try:
        z = TS.adjust(p, ["pro_share"] + TS.H1_PREDS)
        _, rows = TS.model(z, "H1b", "pro_share", TS.H1_PREDS, TS.H1_TESTS)
    finally:
        S["ts_lags"], S["ts_hac_lags"] = keep
    pattern = TS.h1_rule({r["test"]: r for r in rows})
    return [{**r, "h1_pattern": pattern} for r in rows]


def periods(m: str) -> pd.DataFrame:
    """Pooled pro share (pro / windows) and share of all windows per group, before / from h1b_period_split."""
    p = pd.read_csv(TS.PANEL)
    p = p[p["group"].isin(["all"] + S["h1b_parties"])].copy()
    p["period"] = np.where(p["month"] < S["h1b_period_split"], f"before {S['h1b_period_split']}",
                           f"from {S['h1b_period_split']}")
    t = p.groupby(["group", "period"])[[f"{m}_pro", f"{m}_windows"]].sum().reset_index()
    total = t[t["group"] == "all"].set_index("period")[f"{m}_windows"]
    return pd.DataFrame({"method": m, "group": t["group"], "period": t["period"], "windows": t[f"{m}_windows"],
                         "pro_share": (t[f"{m}_pro"] / t[f"{m}_windows"]).round(4),
                         "share_of_windows": (t[f"{m}_windows"] / t["period"].map(total)).round(4)})


def figure_share(series: dict[str, pd.DataFrame], parties: dict[str, pd.DataFrame]) -> None:
    fig = plt.figure(figsize=(9, 7.2))
    grid = fig.add_gridspec(3, 3, height_ratios=[1.2, 1, 1])
    ax = fig.add_subplot(grid[0, :])
    for k, (m, p) in enumerate(series.items()):
        x, y = pd.to_datetime(p["month"]), p["pro_share"]
        if k == 0:
            ax.plot(x, y, "o", ms=2.5, color=MUTED, alpha=0.6)
        ax.plot(x, y.rolling(12, min_periods=6, center=True).mean(), color=PRO, lw=2 if k == 0 else 1.2,
                ls="-" if k == 0 else "--", label=f"{NAMES.get(m, m)}, 12-month mean")
    ax.set_title(f"All parties, monthly (dots: {NAMES.get(next(iter(series)))}, months with "
                 f"≥ {S['h1b_min_windows']} windows)", fontsize=9, loc="left")
    ax.legend(fontsize=8, frameon=False, loc="lower left")
    axes = [ax]
    for i, (party, q) in enumerate(parties.items()):
        a = fig.add_subplot(grid[1 + i // 3, i % 3], sharey=ax, sharex=ax)
        a.plot(q["quarter"].dt.start_time, q["pro_share"], color=PRO, lw=1.2, marker="o", ms=2.5)
        a.set_title(f"{party}, quarterly", fontsize=9, loc="left")
        axes.append(a)
    for a in axes:
        a.set_ylim(0, 1.02)
        a.tick_params(labelsize=8)
        a.grid(axis="y", color=GRID, lw=0.8)
        a.set_axisbelow(True)
        for side in ("top", "right"):
            a.spines[side].set_visible(False)
    fig.supylabel("share of pro windows", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIGURES / "08c_pro_share.png", dpi=200)
    plt.close(fig)


def figure_effects(out: pd.DataFrame) -> None:
    models = list(dict.fromkeys(out["model_label"]))
    fig, axes = plt.subplots(1, 3, figsize=(9, 0.32 * len(models) + 1.4), sharey=True, sharex=True)
    for ax, c in zip(axes, TS.H1_PREDS):
        col = PRED_COLOUR.get(c, ps.C["disasters"])  # concept colour of the predictor
        for i, label in enumerate(models):
            r = out[(out["model_label"] == label) & (out["test"] == f"effect {c}")].iloc[0]
            ax.plot([r["ci_low"], r["ci_high"]], [i, i], color=col, lw=2, solid_capstyle="round")
            ax.plot(r["estimate"], i, "o", ms=6, color=col, mfc=col if i == 0 else ps.L["surface"], mew=1.5)
        ax.axvline(0, color=MUTED, lw=1)
        ax.set_title(TS.LABELS[c], fontsize=9, loc="left")
        ax.tick_params(labelsize=8, length=0)
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
    axes[0].set_yticks(range(len(models)), models)
    axes[0].invert_yaxis()
    fig.supxlabel("standardized effect on the pro share (sum of lags), 95 % CI; filled = main result", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIGURES / "08c_effects.png", dpi=200)
    plt.close(fig)


def main() -> None:
    rows, series, parties = [], {}, {}
    for k, m in enumerate(S["h1b_methods"]):
        if f"{m}_pro_share" not in TS.load("all"):
            print(f"no {m} columns in the panel: run src/06_merge.py with data/processed/predictions/{m}.csv")
            continue
        series[m] = monthly(m)
        rows += [{"method": m, "group": "all", "unit": "month", **r}
                 for r in fit(series[m], S["ts_lags"], S["ts_hac_lags"])]
        if k == 0:
            for party in S["h1b_parties"]:
                parties[party] = quarterly(party, m)
                rows += [{"method": m, "group": party, "unit": "quarter", **r}
                         for r in fit(parties[party], S["h1b_quarter_lags"], S["h1b_quarter_hac_lags"])]
    out = pd.DataFrame(rows).drop(columns=["model", "y"])
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    out.to_csv(TABLES / "08c_h1b_tests.csv", index=False)
    per = pd.concat([periods(m) for m in series])
    per.to_csv(TABLES / "08c_pro_share_periods.csv", index=False)
    print(per.to_string(index=False))
    out["model_label"] = np.where(out["group"] == "all", "all, monthly, " + out["method"].map(NAMES),
                                  out["group"] + ", quarterly")
    figure_share(series, parties)
    figure_effects(out.sort_values("group", key=lambda g: g.ne("all"), kind="stable"))
    show = out[out["test"].str.startswith("effect")][["method", "group", "test", "estimate", "ci_low", "ci_high",
                                                      "p", "n", "h1_pattern"]]
    print(show.round(3).to_string(index=False))
    print(f"wrote {TABLES.relative_to(ROOT)}/08c_h1b_tests.csv and {FIGURES.relative_to(ROOT)}/08c_*.png")


if __name__ == "__main__":
    main()
