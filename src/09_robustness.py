"""Robustness checks of the H1 result (#14).

The H1 model of src/08_timeseries.py (same detrending, lags, Newey-West, Wald tests and H1 rule) is
re-fitted with one change at a time. H1 / H2 count as supported only if the result holds here (#2, #14).

Input : data/processed/panel_monthly.csv               (src/06_merge.py), group "all"
        data/raw/trends/check/A_term_klimawandel_2.csv   (second Trends export, #4; variant skipped if missing)
Output: results/5_evaluation/tables/09_robustness.csv   (one row per variant x attention measure)

Variants
- main:               the H1 model as in 08_timeseries.py
- no_spike_months:    the Trends spike months (spike_months) left out of every series
- trends_reexport:    the second export of the Klimawandel search term instead of the first
- trends_klima:       Google topic "Klima" instead of the search term, with a break dummy from
                      trends_break_month removed together with trend and season
- trends_klimaschutz: Google topic "Klimaschutz" instead of the search term
- temperature_de:     German instead of global temperature anomaly
- disasters_deaths, disasters_affected: deaths or affected people instead of the event count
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
REEXPORT = ROOT / "data" / "raw" / "trends" / "check" / "A_term_klimawandel_2.csv"
PREDS = ["trends", "temperature", "disasters"]
TESTS = {"trends - temperature": (["trends"], ["temperature"]),
         "trends - disasters": (["trends"], ["disasters"])}


def module(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "src" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


TS = module("08_timeseries")
S = TS.S


def reexport() -> pd.Series | None:
    if not REEXPORT.exists():
        return None
    t = module("05_trends").read_export(REEXPORT)
    return t[t["term"] == S["ts_trends_term"]].set_index("month")["index"]


def variants(p: pd.DataFrame) -> dict[str, tuple[pd.DataFrame, list[str]]]:
    """Variant name -> (frame with columns trends, temperature, disasters, measures; extra regressors)."""
    m = S["ts_disaster_measure"]
    base = p[["month"] + list(TS.MEASURES.values())].copy()
    base["trends"] = p[S["ts_trends_term"]]
    base["temperature"] = p["anomaly_global"]
    base["disasters"] = np.log1p(p[f"{m}_global"])
    out = {"main": (base, [])}
    spike = base.copy()
    spike.loc[p["month"].isin(S["spike_months"]), list(TS.MEASURES.values()) + PREDS] = np.nan
    out["no_spike_months"] = (spike, [])
    second = reexport()
    if second is not None:
        out["trends_reexport"] = (base.assign(trends=p["month"].map(second).to_numpy()), [])
    klima = base.assign(trends=p["Klima"], trends_break=(p["month"] >= S["trends_break_month"]).astype(float))
    out["trends_klima"] = (klima, ["trends_break"])
    out["trends_klimaschutz"] = (base.assign(trends=p["Klimaschutz"]), [])
    out["temperature_de"] = (base.assign(temperature=p["anomaly_de"]), [])
    for alt in ("deaths", "affected"):
        if alt != m:
            out[f"disasters_{alt}"] = (base.assign(disasters=np.log1p(p[f"{alt}_global"])), [])
    return out


def summary(variant: str, y: str, rows: list[dict]) -> dict:
    get = {r["test"]: r for r in rows}
    tr, te, di = (get[f"effect {c}"] for c in PREDS)
    d_te, d_di = get["trends - temperature"], get["trends - disasters"]
    a = S["ts_alpha"]
    ok = tr["p"] < a and tr["estimate"] > max(te["estimate"], di["estimate"]) and d_te["p"] < a and d_di["p"] < a
    return {"variant": variant, "y": y, "n": tr["n"],
            "trends": tr["estimate"], "trends_p": tr["p"], "temperature": te["estimate"], "temperature_p": te["p"],
            "disasters": di["estimate"], "disasters_p": di["p"],
            "wald_trends_temperature_p": d_te["p"], "wald_trends_disasters_p": d_di["p"], "h1_supported": ok}


def main() -> None:
    p = TS.load()
    if not REEXPORT.exists():
        print(f"{REEXPORT.relative_to(ROOT)} missing: variant trends_reexport skipped")
    rows = []
    for name, (frame, extra) in variants(p).items():
        cols = list(TS.MEASURES.values()) + PREDS
        z = TS.adjust(frame, ["trends"], extra).join(TS.adjust(frame, [c for c in cols if c != "trends"]))
        for y in TS.MEASURES.values():
            _, tests = TS.model(z, name, y, PREDS, TESTS)
            rows.append(summary(name, y, tests))
    TABLES.mkdir(parents=True, exist_ok=True)
    out = pd.DataFrame(rows)
    out.to_csv(TABLES / "09_robustness.csv", index=False)
    print(out.round(3).to_string(index=False))
    held = out.groupby("y")["h1_supported"].all()
    print("\nH1 holds in every variant:", held.to_dict())
    print(f"wrote {(TABLES / '09_robustness.csv').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
