"""Time-series tests of H1 and H2 on the monthly panel (#12).

Input : data/processed/panel_monthly.csv (src/06_merge.py), group "all" and the two sides
Output: results/4_modeling/tables/08_coefficients.csv  (every coefficient of every model)
        results/4_modeling/tables/08_tests.csv         (cumulative effects, Wald tests, verdicts)
        results/4_modeling/tables/08_granger.csv       (Granger tests in both directions)
        results/4_modeling/figures/08_series.png       (raw monthly series)
        results/4_modeling/figures/08_effects.png      (H1 / H2 effects with confidence intervals)

Rules (docs/dev.md, "Success criteria"; docs/context/methods.md, "Time series"; values in config/settings.yaml)
- Every series is detrended and deseasonalized first: residuals of an OLS fit on a natural cubic spline
  of time (ts_trend_df degrees of freedom) plus calendar-month dummies, then standardized (z-scores), so
  the coefficients are standardized coefficients.
- Disasters enter as log(1 + x) of ts_disaster_measure (events, deaths or affected), because they are
  heavily skewed.
- Every predictor enters with the lags in ts_lags. The effect of a predictor is the sum of its lag
  coefficients (cumulative effect). Standard errors: Newey-West (HAC) with ts_hac_lags.
- Months without sittings have no attention value: they drop out of the regression (not set to 0).
- H1, per attention measure (a) share and (b) main_share: attention ~ Trends + global temperature +
  global disasters. Supported if the Trends effect is significant (p < ts_alpha), larger than both
  physical effects, and both differences are significant in a Wald test.
- H2: attention ~ Trends + German and global temperature + German and non-German disasters; Wald tests
  German vs. global effect. Supported if the German temperature effect is positive and significant and
  larger than the global one, with a significant Wald difference (PR #42). German disasters are rare,
  so the disaster part stays descriptive.
- Effects are reported with (1 - ts_alpha) confidence intervals; p-values only feed the rules.
- Granger (temporal order, not causation): attention and Trends, both directions, lags in
  ts_granger_lags. Rows with a missing lagged value (the first months after each recess) are dropped.
- Government vs. opposition (exploratory): the H1 model separately for the groups "Government parties"
  and "Opposition" of the panel; compared descriptively (both use the same months, so the two fits are
  not independent and no difference test is made).

python src/08_timeseries.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import patsy
import statsmodels.api as sm
import yaml

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import plot_style as ps  # noqa: E402

ps.apply()

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "data" / "processed" / "panel_monthly.csv"
TABLES = ROOT / "results" / "4_modeling" / "tables"
FIGURES = ROOT / "results" / "4_modeling" / "figures"
S = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))
MEASURES = {"a": "share", "b": "main_share"}


SIDES = ["Government parties", "Opposition"]
H1_PREDS = ["trends", "anomaly_global", "disasters_global"]
H1_TESTS = {"trends - temperature": (["trends"], ["anomaly_global"]),
            "trends - disasters": (["trends"], ["disasters_global"])}
H2_PREDS = ["trends", "anomaly_de", "anomaly_global", "disasters_de", "disasters_row"]
H2_TESTS = {"temperature: DE - global": (["anomaly_de"], ["anomaly_global"]),
            "disasters: DE - rest of world": (["disasters_de"], ["disasters_row"])}


def load(group: str = "all") -> pd.DataFrame:
    if not PANEL.exists():
        raise SystemExit(f"{PANEL.relative_to(ROOT)} missing. Run src/06_merge.py first.")
    p = pd.read_csv(PANEL)
    p = p[p["group"] == group].sort_values("month").reset_index(drop=True)
    m = S["ts_disaster_measure"]
    for region in ("de", "row", "global"):
        p[f"disasters_{region}"] = np.log1p(p[f"{m}_{region}"])
    p["trends"] = p[S["ts_trends_term"]]
    return p


def adjust(p: pd.DataFrame, cols: list[str], extra: list[str] = ()) -> pd.DataFrame:
    """Residuals of trend (spline) + calendar-month dummies (+ columns `extra` of p, e.g. a break
    dummy), standardized; missing values stay missing."""
    t = np.arange(len(p), dtype=float)
    cal = pd.to_datetime(p["month"]).dt.month
    X = np.asarray(patsy.dmatrix(f"cr(t, df={S['ts_trend_df']}) + C(cal)", {"t": t, "cal": cal}))
    if len(extra):
        X = np.column_stack([X, p[list(extra)].to_numpy(dtype=float)])
    out = pd.DataFrame(index=p.index)
    for c in cols:
        y = p[c].astype(float)
        ok = y.notna().to_numpy()
        r = pd.Series(np.nan, index=p.index)
        r[ok] = y[ok] - X[ok] @ np.linalg.lstsq(X[ok], y[ok], rcond=None)[0]
        out[c] = (r - r.mean()) / r.std()
    return out


def design(z: pd.DataFrame, preds: list[str]) -> pd.DataFrame:
    """Lagged predictors; column names <predictor>_l<lag>."""
    return pd.DataFrame({f"{c}_l{k}": z[c].shift(k) for c in preds for k in S["ts_lags"]})


def fit(z: pd.DataFrame, y: str, preds: list[str]):
    X = sm.add_constant(design(z, preds))
    d = pd.concat([z[y], X], axis=1).dropna()
    res = sm.OLS(d[y], d[X.columns]).fit(cov_type="HAC", cov_kwds={"maxlags": S["ts_hac_lags"]})
    return res


def contrast(res, plus: list[str], minus: list[str] = ()) -> dict:
    """Sum of the lag coefficients of `plus` minus those of `minus`, with HAC standard error."""
    r = np.zeros(len(res.params))
    for sign, preds in ((1, plus), (-1, minus)):
        for c in preds:
            for k in S["ts_lags"]:
                r[list(res.params.index).index(f"{c}_l{k}")] += sign
    t = res.t_test(r)
    lo, hi = np.squeeze(t.conf_int(alpha=S["ts_alpha"]))
    return {"estimate": float(np.squeeze(t.effect)), "se": float(np.squeeze(t.sd)),
            "ci_low": float(lo), "ci_high": float(hi), "p": float(np.squeeze(t.pvalue))}


def model(z: pd.DataFrame, name: str, y: str, preds: list[str], tests: dict[str, tuple]) -> tuple[list, list]:
    res = fit(z, y, preds)
    coefs = [{"model": name, "y": y, "term": term, "coef": res.params[term], "se": res.bse[term],
              "p": res.pvalues[term]} for term in res.params.index]
    rows = [{"model": name, "y": y, "test": f"effect {c}", **contrast(res, [c])} for c in preds]
    rows += [{"model": name, "y": y, "test": label, **contrast(res, *pm)} for label, pm in tests.items()]
    for row in rows:
        row.update(n=int(res.nobs), r2=res.rsquared)
    return coefs, rows


def granger(z: pd.DataFrame, cause: str, effect: str, lags: int) -> dict:
    """F-test: do lags of `cause` improve the prediction of `effect` beyond its own lags?"""
    own = pd.DataFrame({f"{effect}_l{k}": z[effect].shift(k) for k in range(1, lags + 1)})
    other = pd.DataFrame({f"{cause}_l{k}": z[cause].shift(k) for k in range(1, lags + 1)})
    d = pd.concat([z[effect], own, other], axis=1).dropna()
    full = sm.OLS(d[effect], sm.add_constant(d[list(own) + list(other)])).fit()
    restricted = sm.OLS(d[effect], sm.add_constant(d[list(own)])).fit()
    f, p, _ = full.compare_f_test(restricted)
    return {"cause": cause, "effect": effect, "lags": lags, "F": f, "p": p, "n": int(full.nobs)}


def h1_rule(get: dict[str, dict]) -> bool:
    """H1 (docs/dev.md, "Success criteria"): Trends effect significant, larger than both physical effects,
    both Wald differences significant. `get`: test name -> row of one H1 fit."""
    a = S["ts_alpha"]
    tr, temp, dis = get["effect trends"], get["effect anomaly_global"], get["effect disasters_global"]
    return bool(tr["p"] < a and tr["estimate"] > max(temp["estimate"], dis["estimate"])
                and get["trends - temperature"]["p"] < a and get["trends - disasters"]["p"] < a)


def h2_rule(get: dict[str, dict]) -> bool:
    """H2 (PR #42): German temperature effect positive and significant, larger than the global one,
    Wald difference significant. Disasters stay descriptive (German events are rare)."""
    a, de, diff = S["ts_alpha"], get["effect anomaly_de"], get["temperature: DE - global"]
    return bool(de["p"] < a and de["estimate"] > 0 and diff["p"] < a and diff["estimate"] > 0)


def verdict(rows: list[dict], name: str, y: str) -> dict:
    """Rule of hypothesis `name` (H1 or H2) for one attention measure, before the robustness checks."""
    get = {r["test"]: r for r in rows if r["model"] == name and r["y"] == y}
    ok = (h1_rule if name == "H1" else h2_rule)(get)
    return {"model": name, "y": y, "test": f"{name} supported (before robustness checks)", "estimate": float(ok)}


def figure(p: pd.DataFrame) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    series = [("share", "Attention (a): share of climate sentences"),
              ("main_share", "Attention (b): share of main-topic speeches"),
              ("trends", f"Google Trends: {S['ts_trends_term']}"),
              ("anomaly_global", "Global temperature anomaly (°C)"),
              ("anomaly_de", "German temperature anomaly (°C)"),
              (f"{S['ts_disaster_measure']}_global", f"EM-DAT disasters, global ({S['ts_disaster_measure']})")]
    fig, axes = plt.subplots(len(series), 1, figsize=(9, 11), sharex=True)
    x = pd.to_datetime(p["month"])
    colour = {"share": ps.C["bundestag"], "main_share": ps.C["bundestag_2"], "trends": ps.C["trends"],
              "anomaly_global": ps.C["temperature"], "anomaly_de": ps.C["temperature_de"]}
    for ax, (c, title) in zip(axes, series):
        ax.plot(x, p[c], lw=0.9, color=colour.get(c, ps.C["disasters"]), ls="--" if c == "anomaly_de" else "-")
        ax.set_title(title, fontsize=9, loc="left")
        ax.tick_params(labelsize=8)
    fig.tight_layout()
    fig.savefig(FIGURES / "08_series.png", dpi=150)
    plt.close(fig)


COLORS = [ps.C["bundestag"], ps.C["bundestag_2"]]  # one per attention measure (config/design.yaml)
LABELS = {"trends": "Google Trends", "anomaly_global": "Temperature, global", "disasters_global": "Disasters, global",
          "anomaly_de": "Temperature, Germany", "disasters_de": "Disasters, Germany",
          "disasters_row": "Disasters, rest of world", "share": "(a) climate sentences",
          "main_share": "(b) main-topic speeches"}


def effects_figure(tests: pd.DataFrame) -> None:
    """Cumulative effects with confidence intervals: H1 (left) and H2 (right), one colour per measure."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), sharex=True)
    for ax, (name, preds) in zip(axes, (("H1", H1_PREDS), ("H2", H2_PREDS))):
        for j, y in enumerate(MEASURES.values()):
            for i, c in enumerate(preds):
                r = tests[(tests["model"] == name) & (tests["y"] == y) & (tests["test"] == f"effect {c}")].iloc[0]
                pos = i + (j - 0.5) * 0.3
                ax.plot([r["ci_low"], r["ci_high"]], [pos, pos], color=COLORS[j], lw=2, solid_capstyle="round")
                ax.plot(r["estimate"], pos, "o", ms=6, color=COLORS[j], mec=ps.L["surface"], mew=1.5,
                        label=LABELS[y] if i == 0 else None)
        ax.set_yticks(range(len(preds)), [LABELS[c] for c in preds], fontsize=8)
        ax.invert_yaxis()
        ax.axvline(0, color=ps.L["axis"], lw=1)
        ax.set_title(name, fontsize=9, loc="left")
        ax.tick_params(labelsize=8)
        ax.grid(axis="x", color=ps.L["grid"], lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_xlabel("standardized effect (sum of lags 0-3), 95 % CI", fontsize=8)
    axes[1].set_xlabel("standardized effect (sum of lags 0-3), 95 % CI", fontsize=8)
    handles = [plt.Line2D([], [], color=c, marker="o", lw=2, ms=6, mec=ps.L["surface"], mew=1.5) for c in COLORS]
    fig.legend(handles, [LABELS[y] for y in MEASURES.values()], loc="upper center", ncol=2, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(FIGURES / "08_effects.png", dpi=200)
    plt.close(fig)


def main() -> None:
    p = load()
    cols = ["share", "main_share", "trends", "anomaly_global", "anomaly_de",
            "disasters_global", "disasters_de", "disasters_row"]
    z = adjust(p, cols)
    coefs, tests, grang = [], [], []
    for y in MEASURES.values():
        c, t = model(z, "H1", y, H1_PREDS, H1_TESTS)
        coefs += c
        tests += t + [verdict(t, "H1", y)]
        c, t = model(z, "H2", y, H2_PREDS, H2_TESTS)
        coefs += c
        tests += t + [verdict(t, "H2", y)]
        for lags in S["ts_granger_lags"]:
            grang += [granger(z, "trends", y, lags), granger(z, y, "trends", lags)]
    for side in SIDES:
        zs = adjust(load(side), list(MEASURES.values()) + H1_PREDS)
        for y in MEASURES.values():
            c, t = model(zs, f"H1 {side}", y, H1_PREDS, H1_TESTS)
            coefs += c
            tests += t
    TABLES.mkdir(parents=True, exist_ok=True)
    for name, rows in (("coefficients", coefs), ("tests", tests), ("granger", grang)):
        pd.DataFrame(rows).to_csv(TABLES / f"08_{name}.csv", index=False)
    figure(p)
    out = pd.DataFrame(tests)
    effects_figure(out)
    print(out[out["model"].isin(["H1", "H2"])].round(3).to_string(index=False))
    side = out[out["model"].str.startswith("H1 ") & (out["test"] == "effect trends")]
    print("\nTrends effect by side:\n" + side[["model", "y", "estimate", "se", "p", "n"]].round(3).to_string(index=False))
    print(f"wrote {TABLES.relative_to(ROOT)}/08_*.csv and {FIGURES.relative_to(ROOT)}/08_series.png, 08_effects.png")


if __name__ == "__main__":
    main()
